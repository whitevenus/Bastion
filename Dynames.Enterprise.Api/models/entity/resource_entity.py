from sqlalchemy import Column, Integer, String, DateTime, BigInteger
from models.entity.user_entity import Base


class ResourceEntity(Base):
    __tablename__ = 'Resource'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ResourceId = Column(BigInteger)
    ResourceName = Column(String)
    ResourceDesc = Column(String)
    Path = Column(String)
    Icon = Column(String)
    Type = Column(String)
    ParentId = Column(BigInteger)
    Meta = Column(String)
    Component = Column(String)
    Name = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(String)
    IsDelete = Column(String)
