from sqlalchemy import Column, Integer,BigInteger, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class LabelDimensionEntity(Base):
    __tablename__ = 'LabelDimension'
    Id = Column(BigInteger, primary_key=True, autoincrement=True)
    TenantId = Column(String)
    LabelDimCode = Column(String)
    LabelDimName = Column(String)
    LabelDimType = Column(String)
    LabelDimLevel1 = Column(String)
    LabelDimLevel2 = Column(String)
    LabelDimLevel3 = Column(String)
    LabelDimParent = Column(String)
    LabelSample = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(Integer)
    IsDelete = Column(Integer)
    LabelDimNameEN = Column(String)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}