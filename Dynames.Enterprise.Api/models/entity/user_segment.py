from sqlalchemy import Column, Integer, String, Date, DateTime,Time,Enum as SqlEnum,BigInteger
from sqlalchemy.orm import declarative_base
import json


Base = declarative_base()

class UserSegmentEntity(Base):
    __tablename__ = 'UserSegment'
    
    Id = Column(BigInteger, primary_key=True, autoincrement=True)
    SegmentId = Column(BigInteger)
    TenantId = Column(String)
    SegmentName = Column(String)
    SegmentType = Column(String)
    CalcType = Column(String)
    ConditionSql = Column(String)
    ConditionFilter = Column(String)
    UserCount = Column(Integer)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(Integer)
    IsDelete = Column(Integer)
    CreatedUserId = Column(BigInteger)
    UpdatedUserId = Column(BigInteger)
    ValueType = Column(String)
    Sync3Party = Column(Integer)
    CrowdPackId = Column(String)

    def set_condition_filter(self, filter_dict):
        """Convet SegmentFilterDict to json """
        self.ConditionFilter = json.dumps(filter_dict.json())  #using Pydantic's dict()

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
