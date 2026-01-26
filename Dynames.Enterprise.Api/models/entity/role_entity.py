from sqlalchemy import Column, Integer, String, BigInteger, DateTime, Boolean
from models.entity.user_entity import Base


class RoleEntity(Base):
    __tablename__ = 'Role'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    RoleId = Column(BigInteger)
    RoleName = Column(String)
    RoleDesc = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(String)
    IsDelete = Column(String)
    CreatedUserId = Column(BigInteger)
    UpdatedUserId = Column(BigInteger)
    # 角色继承相关字段
    ParentRoleId = Column(BigInteger, name='parent_role_id')
    RoleLevel = Column(Integer, default=1, name='role_level')
    InheritPermissions = Column(Boolean, default=True, name='inherit_permissions')


class RoleResourceRefEntity(Base):
    __tablename__ = 'RoleResourceRef'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    RoleId = Column(BigInteger)
    ResourceId = Column(BigInteger)
    CreatedAt = Column(DateTime)


class RoleButtonRefEntity(Base):
    __tablename__ = 'RoleButtonRef'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    RoleId = Column(BigInteger)
    ButtonId = Column(BigInteger)
    CreatedAt = Column(DateTime)
