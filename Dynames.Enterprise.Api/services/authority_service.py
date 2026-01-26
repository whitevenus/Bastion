# from lib.db.sqlserver_orm import sqlserver_utils
from lib.utils.aes_util import aesUtil
from lib.utils.date_util import DateUtils
from models.entity.tenant.tenant_entity import TenantEntity
from models.entity.user_entity import UserEntity
from lib.utils.token_util import tokenUtil
from models.view.login import loginView
from loguru import logger
from lib.config import AES_KEY, VUE_AES_KEY, SSO_CLIENT_ID, SSO_AUTHORITY_URI, token_valid_hours
from lib.utils.ms_sso_util import msSsoUtil
from lib.db.pg_orm import postgres_utils
from models.response import RespData
aes_util = aesUtil(VUE_AES_KEY, AES_KEY)
token_valid_hours = float(token_valid_hours) or 24
token_util = tokenUtil(AES_KEY, token_valid_hours)
ms_sso_util = msSsoUtil(SSO_AUTHORITY_URI, SSO_CLIENT_ID)


class authorityService:
    def __init__(self):
        self.aes_util = aes_util
        self.token_util = token_util
        # self.db = sqlserver_utils
        self.db=postgres_utils
        self.ms_sso_util = ms_sso_util

    def validate_atom_user(self, user_info, password):
        password_frontend = self.aes_util.decrypt_frontend(password)
        password_backend = self.aes_util.decrypt_backend(user_info.Password)
        assert password_frontend == password_backend
        assert user_info.Type != "Microsoft"

    def validate_demo_atom_user(self, user_info, password):
      
        password_backend = self.aes_util.decrypt_backend(user_info.Password)
        assert password == password_backend
        assert user_info.Type != "Microsoft"

    def login(self, user_name: str, password: str):
        try:
            from datetime import datetime, timedelta
            from services.security_config_service import SecurityConfigService
            
            user_info = self._get_user_info(user_name)
            
            # 获取安全配置
            security_config_service = SecurityConfigService()
            config_result = security_config_service.get_security_config()
            # RespData().success() 返回的是字典，需要检查 'code' 键
            if config_result.get('code') not in ["200", 200]:
                logger.warning("无法获取安全配置，使用默认值")
                max_login_attempts = 5
                lockout_duration_minutes = 30
                password_expiration_days = 90
                session_timeout_minutes = 120  # 默认 120 分钟 = 2 小时
            else:
                config_data = config_result.get('data', {})
                max_login_attempts = config_data.get('maxLoginAttempts', 5)
                lockout_duration_minutes = config_data.get('accountLockoutDuration', 30)
                password_expiration_days = config_data.get('passwordExpirationDays', 90)
                session_timeout_minutes = config_data.get('sessionTimeout', 120)  # 单位：分钟
            
            # 检查账户是否被锁定
            now = datetime.now()
            if user_info.LockedUntil and user_info.LockedUntil > now:
                # 账户仍被锁定
                remaining_minutes = int((user_info.LockedUntil - now).total_seconds() / 60)
                logger.warning(f"账户被锁定，剩余时间: {remaining_minutes} 分钟")
                raise Exception(f"账户已被锁定，请在 {remaining_minutes} 分钟后重试")
            elif user_info.LockedUntil and user_info.LockedUntil <= now:
                # 锁定时间已过，重置尝试次数
                logger.info(f"账户锁定时间已过，重置尝试次数")
                user_info.TryCount = 0
                user_info.LockedUntil = None
                self.db.update(user_info)
            
            # 检查密码是否过期
            if user_info.PasswordExpiredAt and user_info.PasswordExpiredAt <= now:
                logger.warning(f"密码已过期")
                raise Exception("密码已过期")
            
            # 验证密码
            try:
                self.validate_atom_user(user_info, password)
            except Exception as e:
                # 密码验证失败，增加尝试次数
                try_count = (user_info.TryCount or 0) + 1
                user_info.TryCount = try_count
                
                if try_count >= max_login_attempts:
                    # 超过最大尝试次数，锁定账户
                    locked_until = now + timedelta(minutes=lockout_duration_minutes)
                    user_info.LockedUntil = locked_until
                    logger.warning(f"账户因登录失败次数过多被锁定，锁定至: {locked_until}")
                    self.db.update(user_info)
                    raise Exception(f"登录失败次数过多，账户已被锁定 {lockout_duration_minutes} 分钟")
                else:
                    # 更新尝试次数
                    remaining_attempts = max_login_attempts - try_count
                    logger.warning(f"密码错误，剩余尝试次数: {remaining_attempts}")
                    self.db.update(user_info)
                    raise Exception(f"用户名或密码错误，剩余尝试次数: {remaining_attempts}")
            
            # 登录成功，重置尝试次数和锁定时间
            user_info.TryCount = 0
            user_info.LockedUntil = None
            self._update_login_time(user_info)
            
            # 如果密码过期时间未设置，根据安全配置设置
            if not user_info.PasswordExpiredAt:
                password_expired_at = now + timedelta(days=password_expiration_days)
                user_info.PasswordExpiredAt = password_expired_at
                self.db.update(user_info)
                logger.info(f"设置密码过期时间: {password_expired_at}")

            time_zone = self._get_time_zone(user_info.TenantId)

            payload = {k: v for k, v in user_info.__dict__.items() if
                       k in ['TenantId', 'UserId', 'UserName', 'RoleId', 'Type', 'Email']}
            
            # 从安全配置获取 token 过期时间（分钟转小时）
            token_hours = session_timeout_minutes / 60.0
            logger.info(f"Token 过期时间: {session_timeout_minutes} 分钟 ({token_hours} 小时)")
            payload_w_token = self.token_util.generate_token(payload, hours=token_hours)
            login_view = loginView.from_entity(payload_w_token, time_zone)
            return login_view

        except Exception as e:
            logger.error(f'login error {e}')
            raise e
        
    def demo_login(self, user_name: str, password: str):
        try:
            user_info = self._get_user_info(user_name)

            time_zone = self._get_time_zone(user_info.TenantId)

            self.validate_demo_atom_user(user_info, password)

            # 获取安全配置中的 token 过期时间
            from services.security_config_service import SecurityConfigService
            security_config_service = SecurityConfigService()
            config_result = security_config_service.get_security_config()
            if config_result.get('code') in ["200", 200]:
                config_data = config_result.get('data', {})
                session_timeout_minutes = config_data.get('sessionTimeout', 120)
            else:
                session_timeout_minutes = 120  # 默认 120 分钟
            
            token_hours = session_timeout_minutes / 60.0
            logger.info(f"Demo login - Token 过期时间: {session_timeout_minutes} 分钟 ({token_hours} 小时)")

            payload = {k: v for k, v in user_info.__dict__.items() if
                       k in ['TenantId', 'UserId', 'UserName', 'RoleId', 'Type', 'Email']}
            payload_w_token = self.token_util.generate_token(payload, hours=token_hours)
            login_view = loginView.from_entity(payload_w_token, time_zone)
            self._update_login_time(user_info)
            return login_view

        except Exception as e:
            logger.error(f'login error {e}')
            return None

    def sso_login_util(self, tenantId, email: str):

        try:
            user_info = self._get_user_from_email(tenantId, email)

            self.validate_ms_user(tenantId, email, user_info)

            # 获取安全配置中的 token 过期时间
            from services.security_config_service import SecurityConfigService
            security_config_service = SecurityConfigService()
            config_result = security_config_service.get_security_config()
            if config_result.get('code') in ["200", 200]:
                config_data = config_result.get('data', {})
                session_timeout_minutes = config_data.get('sessionTimeout', 120)
            else:
                session_timeout_minutes = 120  # 默认 120 分钟
            
            token_hours = session_timeout_minutes / 60.0
            logger.info(f"SSO login - Token 过期时间: {session_timeout_minutes} 分钟 ({token_hours} 小时)")

            time_zone = self._get_time_zone(user_info.TenantId)
            payload = {k: v for k, v in user_info.__dict__.items() if
                       k in ['TenantId', 'UserId', 'UserName', 'RoleId', 'Type', 'TenantId', 'Email']}

            payload_w_token = self.token_util.generate_token(payload, hours=token_hours)
            login_view = loginView.from_entity(payload_w_token, time_zone)
            self._update_login_time(user_info)
            return login_view

        except Exception as e:
            logger.error(f'login error {e}')
            return None

    def validate_ms_user(self, tenantId, email, user_info):
        assert user_info.Type == "Microsoft"
        assert user_info.Email == email
        assert user_info.TenantId == tenantId
        assert user_info.Password is None

    def sso_login(self, idToken):
        tenantId, email = self.ms_sso_util.aad_access_token_decoder(idToken)
        # login with sso
        login_view = self.sso_login_util(tenantId, email)
        return login_view

    def _get_user_info(self, user_name):
        condition = [UserEntity.Email == user_name, UserEntity.Status == 1]

        users = self.db.get_unique(UserEntity, condition)
        return users

    def _get_user_from_email(self, tenantId, email):
        condition = [UserEntity.Email == email, UserEntity.Status == 1,
                     UserEntity.TenantId == tenantId]

        users = self.db.get_unique(UserEntity, condition)
        return users

    def _get_time_zone(self, tenant_id):
        condition = [TenantEntity.TenantId == tenant_id]
        tenant = self.db.get_unique(TenantEntity, condition)
        return tenant.TimeZone

    def _update_login_time(self, user_info):
        """更新登录时间，并重置登录尝试次数和锁定状态"""
        user_info.LastLoginAt = DateUtils.new_to_yyyymmddhhmmss()
        user_info.TryCount = 0
        user_info.LockedUntil = None
        self.db.update(user_info)

    def validate_token(self, token):
        payload = self.token_util.validate_token(token)
        if payload is None:
            logger.info('token is invalid')
            return ''
        elif self.token_util.validate_subscription(payload) != "1":
            logger.info('No valid subscription')
            return ''
        else:
            return payload.get('Email','')

