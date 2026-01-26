from sqlalchemy import Column, BigInteger, String, Integer, Boolean, DateTime
from sqlalchemy.sql import func
from models.entity.user_entity import Base


class SecurityConfigEntity(Base):
    """安全配置实体类（全账号通用）"""
    __tablename__ = 'security_config'
    
    ConfigId = Column(BigInteger, primary_key=True, name='config_id')
    
    # 密码策略
    MinPasswordLength = Column(Integer, default=8, name='min_password_length')
    RequireUppercase = Column(Boolean, default=True, name='require_uppercase')
    RequireLowercase = Column(Boolean, default=True, name='require_lowercase')
    RequireNumbers = Column(Boolean, default=True, name='require_numbers')
    RequireSpecialChars = Column(Boolean, default=True, name='require_special_chars')
    PasswordExpirationDays = Column(Integer, default=90, name='password_expiration_days')
    
    # 登录策略
    MaxLoginAttempts = Column(Integer, default=5, name='max_login_attempts')
    AccountLockoutDuration = Column(Integer, default=30, name='account_lockout_duration')
    SessionTimeout = Column(Integer, default=120, name='session_timeout')
    EnableTwoFactorAuth = Column(Boolean, default=False, name='enable_two_factor_auth')
    
    # 数据加密
    EnableDataEncryption = Column(Boolean, default=True, name='enable_data_encryption')
    
    # 审计字段
    CreatedAt = Column(DateTime, server_default=func.now(), name='created_at')
    UpdatedAt = Column(DateTime, server_default=func.now(), onupdate=func.now(), name='updated_at')
    CreatedUserId = Column(BigInteger, name='created_user_id')
    UpdatedUserId = Column(BigInteger, name='updated_user_id')

