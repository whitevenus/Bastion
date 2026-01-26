from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SecurityConfigView(BaseModel):
    """安全配置视图模型（全账号通用）"""
    configId: Optional[int] = None
    
    # 密码策略
    minPasswordLength: int = 8
    requireUppercase: bool = True
    requireLowercase: bool = True
    requireNumbers: bool = True
    requireSpecialChars: bool = True
    passwordExpirationDays: int = 90
    
    # 登录策略
    maxLoginAttempts: int = 5
    accountLockoutDuration: int = 30
    sessionTimeout: int = 120
    enableTwoFactorAuth: bool = False
    
    # 数据加密
    enableDataEncryption: bool = True
    
    # 审计字段
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    createdUserId: Optional[int] = None
    updatedUserId: Optional[int] = None
    
    @classmethod
    def from_entity(cls, entity):
        """从实体对象转换为视图对象"""
        return cls(
            configId=entity.ConfigId,
            minPasswordLength=entity.MinPasswordLength or 8,
            requireUppercase=entity.RequireUppercase if entity.RequireUppercase is not None else True,
            requireLowercase=entity.RequireLowercase if entity.RequireLowercase is not None else True,
            requireNumbers=entity.RequireNumbers if entity.RequireNumbers is not None else True,
            requireSpecialChars=entity.RequireSpecialChars if entity.RequireSpecialChars is not None else True,
            passwordExpirationDays=entity.PasswordExpirationDays or 90,
            maxLoginAttempts=entity.MaxLoginAttempts or 5,
            accountLockoutDuration=entity.AccountLockoutDuration or 30,
            sessionTimeout=entity.SessionTimeout or 120,
            enableTwoFactorAuth=entity.EnableTwoFactorAuth if entity.EnableTwoFactorAuth is not None else False,
            enableDataEncryption=entity.EnableDataEncryption if entity.EnableDataEncryption is not None else True,
            createdAt=entity.CreatedAt.strftime("%Y-%m-%d %H:%M:%S") if entity.CreatedAt else None,
            updatedAt=entity.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S") if entity.UpdatedAt else None,
            createdUserId=entity.CreatedUserId,
            updatedUserId=entity.UpdatedUserId
        )
    
    class Config:
        from_attributes = True

