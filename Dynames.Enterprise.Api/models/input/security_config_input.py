from pydantic import BaseModel, Field
from typing import Optional


class SecurityConfigInput(BaseModel):
    """安全配置输入模型（用于更新，全账号通用）"""
    
    # 密码策略
    minPasswordLength: Optional[int] = Field(None, description="最小密码长度")
    requireUppercase: Optional[bool] = Field(None, description="要求大写字母")
    requireLowercase: Optional[bool] = Field(None, description="要求小写字母")
    requireNumbers: Optional[bool] = Field(None, description="要求数字")
    requireSpecialChars: Optional[bool] = Field(None, description="要求特殊字符")
    passwordExpirationDays: Optional[int] = Field(None, description="密码过期天数")
    
    # 登录策略
    maxLoginAttempts: Optional[int] = Field(None, description="最大登录尝试次数")
    accountLockoutDuration: Optional[int] = Field(None, description="账户锁定时长（分钟）")
    sessionTimeout: Optional[int] = Field(None, description="会话超时时间（分钟）")
    enableTwoFactorAuth: Optional[bool] = Field(None, description="启用双因素认证")
    
    # 数据加密
    enableDataEncryption: Optional[bool] = Field(None, description="启用数据加密")
    
    updatedUserId: Optional[int] = Field(None, description="更新用户ID")

