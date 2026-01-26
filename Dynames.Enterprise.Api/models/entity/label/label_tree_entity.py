from sqlalchemy import Column, Integer,BigInteger, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class LabelTreeEntity(Base):
    __tablename__ = 'LabelTree'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    LabelLevelName = Column(String)
    ParentId = Column(String)
    Level = Column(String)
    CreatedAt = Column(DateTime)
    LabelLevelNameEn = Column(String)
