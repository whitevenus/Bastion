from sqlalchemy import Column, Integer, String, DateTime, BigInteger
from models.entity.user_entity import Base


class ButtonEntity(Base):
    __tablename__ = 'Button'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ButtonId = Column(BigInteger)
    ButtonName = Column(String)
    ButtonDesc = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(String)
    IsDelete = Column(String)
    ParentId = Column(BigInteger)
