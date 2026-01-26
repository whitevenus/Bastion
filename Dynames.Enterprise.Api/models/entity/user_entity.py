from sqlalchemy import Column, Integer, String, DateTime, BigInteger
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class UserEntity(Base):
    __tablename__ = 'Users'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    UserId = Column(BigInteger)
    UserName = Column(String)
    Password = Column(String)
    Type = Column(String)
    Email = Column(String)
    RoleId = Column(BigInteger)
    CreatedUserId = Column(BigInteger)
    UpdatedUserId = Column(BigInteger)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    TryCount = Column(Integer, default=0)  # 登录尝试次数
    LastLoginAt = Column(String)
    Avatar = Column(String)
    Style = Column(String)
    Status = Column(String)
    IsDelete = Column(String)
    PasswordExpiredAt = Column(DateTime, name='password_expired_at')  # 密码过期时间
    LockedUntil = Column(DateTime, name='locked_until')  # 账户锁定到期时间
