from sqlalchemy import Column, Integer,BigInteger, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base

Base = declarative_base()



class LabelDimesionWebEntity(Base):
    __tablename__ = "LabelDimensionWeb"
    Id = Column(Integer, primary_key=True, autoincrement=True)
    TenantId = Column(String)
    LabelDimCode = Column(String)
    UseType = Column(String)
    Idx = Column(Integer)
