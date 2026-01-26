from sqlalchemy import Column, Integer,BigInteger, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base

Base = declarative_base()




class LabelDimensionTypeEntity(Base):
    __tablename__ = 'LabelDimensionType'
    Id = Column(Integer, primary_key=True)
    TenantId = Column(String)
    LabelDimId = Column(String)
    LabelDimCode = Column(String)
    DataType = Column(String)
    CreatedAt = Column(DateTime)
    LikedCount = Column(String)
