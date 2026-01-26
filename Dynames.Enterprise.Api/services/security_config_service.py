from datetime import datetime
from lib.db.pg_orm import postgres_utils
from models.entity.security_config_entity import SecurityConfigEntity
from models.input.security_config_input import SecurityConfigInput
from models.view.security_config_view import SecurityConfigView
from models.response import RespData
from loguru import logger
from lib.utils.date_util import DateUtils


class SecurityConfigService:
    """安全配置服务类"""
    
    def __init__(self):
        self.conn = postgres_utils
    
    def get_security_config(self) -> RespData:
        """
        获取安全配置（全账号通用）
        
        Returns:
            安全配置信息
        """
        try:
            logger.info("获取安全配置（全账号通用）")
            
            with self.conn.Session() as session:
                config = session.query(SecurityConfigEntity).first()
                
                if not config:
                    # 如果不存在，返回默认配置
                    logger.info("安全配置不存在，返回默认配置")
                    default_config = SecurityConfigView(
                        minPasswordLength=8,
                        requireUppercase=True,
                        requireLowercase=True,
                        requireNumbers=True,
                        requireSpecialChars=True,
                        passwordExpirationDays=90,
                        maxLoginAttempts=5,
                        accountLockoutDuration=30,
                        sessionTimeout=120,
                        enableTwoFactorAuth=False,
                        enableDataEncryption=True
                    )
                    return RespData().success(default_config.model_dump())
                
                config_view = SecurityConfigView.from_entity(config)
                logger.info(f"成功获取安全配置: configId={config.ConfigId}")
                return RespData().success(config_view.model_dump())
                
        except Exception as e:
            logger.error(f"获取安全配置失败: {str(e)}")
            logger.exception(e)
            return RespData().fail(500, f"获取安全配置失败: {str(e)}")
    
    def update_security_config(self, config_input: SecurityConfigInput) -> RespData:
        """
        更新安全配置（如果不存在则创建，全账号通用）
        
        Args:
            config_input: 安全配置输入模型
        
        Returns:
            更新结果
        """
        try:
            logger.info("更新安全配置（全账号通用）")
            
            with self.conn.Session() as session:
                # 查找现有配置（全账号通用，只查询第一条）
                config = session.query(SecurityConfigEntity).first()
                
                if not config:
                    # 如果不存在，创建新配置
                    logger.info("安全配置不存在，创建新配置")
                    config = SecurityConfigEntity(
                        MinPasswordLength=config_input.minPasswordLength or 8,
                        RequireUppercase=config_input.requireUppercase if config_input.requireUppercase is not None else True,
                        RequireLowercase=config_input.requireLowercase if config_input.requireLowercase is not None else True,
                        RequireNumbers=config_input.requireNumbers if config_input.requireNumbers is not None else True,
                        RequireSpecialChars=config_input.requireSpecialChars if config_input.requireSpecialChars is not None else True,
                        PasswordExpirationDays=config_input.passwordExpirationDays or 90,
                        MaxLoginAttempts=config_input.maxLoginAttempts or 5,
                        AccountLockoutDuration=config_input.accountLockoutDuration or 30,
                        SessionTimeout=config_input.sessionTimeout or 120,
                        EnableTwoFactorAuth=config_input.enableTwoFactorAuth if config_input.enableTwoFactorAuth is not None else False,
                        EnableDataEncryption=config_input.enableDataEncryption if config_input.enableDataEncryption is not None else True,
                        CreatedUserId=config_input.updatedUserId,
                        UpdatedUserId=config_input.updatedUserId
                    )
                    session.add(config)
                    logger.info(f"创建新安全配置: tenantId={config_input.tenantId}")
                else:
                    # 更新现有配置
                    changes = []
                    
                    if config_input.minPasswordLength is not None:
                        if config.MinPasswordLength != config_input.minPasswordLength:
                            changes.append(f"最小密码长度: {config.MinPasswordLength} → {config_input.minPasswordLength}")
                        config.MinPasswordLength = config_input.minPasswordLength
                    
                    if config_input.requireUppercase is not None:
                        if config.RequireUppercase != config_input.requireUppercase:
                            changes.append(f"要求大写字母: {config.RequireUppercase} → {config_input.requireUppercase}")
                        config.RequireUppercase = config_input.requireUppercase
                    
                    if config_input.requireLowercase is not None:
                        if config.RequireLowercase != config_input.requireLowercase:
                            changes.append(f"要求小写字母: {config.RequireLowercase} → {config_input.requireLowercase}")
                        config.RequireLowercase = config_input.requireLowercase
                    
                    if config_input.requireNumbers is not None:
                        if config.RequireNumbers != config_input.requireNumbers:
                            changes.append(f"要求数字: {config.RequireNumbers} → {config_input.requireNumbers}")
                        config.RequireNumbers = config_input.requireNumbers
                    
                    if config_input.requireSpecialChars is not None:
                        if config.RequireSpecialChars != config_input.requireSpecialChars:
                            changes.append(f"要求特殊字符: {config.RequireSpecialChars} → {config_input.requireSpecialChars}")
                        config.RequireSpecialChars = config_input.requireSpecialChars
                    
                    if config_input.passwordExpirationDays is not None:
                        if config.PasswordExpirationDays != config_input.passwordExpirationDays:
                            changes.append(f"密码过期天数: {config.PasswordExpirationDays} → {config_input.passwordExpirationDays}")
                        config.PasswordExpirationDays = config_input.passwordExpirationDays
                    
                    if config_input.maxLoginAttempts is not None:
                        if config.MaxLoginAttempts != config_input.maxLoginAttempts:
                            changes.append(f"最大登录尝试次数: {config.MaxLoginAttempts} → {config_input.maxLoginAttempts}")
                        config.MaxLoginAttempts = config_input.maxLoginAttempts
                    
                    if config_input.accountLockoutDuration is not None:
                        if config.AccountLockoutDuration != config_input.accountLockoutDuration:
                            changes.append(f"账户锁定时长: {config.AccountLockoutDuration} → {config_input.accountLockoutDuration}")
                        config.AccountLockoutDuration = config_input.accountLockoutDuration
                    
                    if config_input.sessionTimeout is not None:
                        if config.SessionTimeout != config_input.sessionTimeout:
                            changes.append(f"会话超时时间: {config.SessionTimeout} → {config_input.sessionTimeout}")
                        config.SessionTimeout = config_input.sessionTimeout
                    
                    if config_input.enableTwoFactorAuth is not None:
                        if config.EnableTwoFactorAuth != config_input.enableTwoFactorAuth:
                            changes.append(f"启用双因素认证: {config.EnableTwoFactorAuth} → {config_input.enableTwoFactorAuth}")
                        config.EnableTwoFactorAuth = config_input.enableTwoFactorAuth
                    
                    if config_input.enableDataEncryption is not None:
                        if config.EnableDataEncryption != config_input.enableDataEncryption:
                            changes.append(f"启用数据加密: {config.EnableDataEncryption} → {config_input.enableDataEncryption}")
                        config.EnableDataEncryption = config_input.enableDataEncryption
                    
                    if config_input.updatedUserId is not None:
                        config.UpdatedUserId = config_input.updatedUserId
                    
                    config.UpdatedAt = datetime.now()
                    
                    logger.info(f"更新安全配置，修改了 {len(changes)} 个字段")
                    if changes:
                        logger.debug(f"修改详情: {', '.join(changes)}")
                
                session.commit()
                
                # 返回更新后的配置
                session.refresh(config)
                config_view = SecurityConfigView.from_entity(config)
                
                logger.info(f"成功更新安全配置: configId={config.ConfigId}")
                return RespData().success(config_view.model_dump())
                
        except Exception as e:
            logger.error(f"更新安全配置失败: {str(e)}")
            logger.exception(e)
            return RespData().fail(500, f"更新安全配置失败: {str(e)}")

