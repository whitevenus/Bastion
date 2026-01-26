from re import S
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()


class StrategyEntity(Base):
    __tablename__ = 'Strategy'
    Id = Column(Integer, primary_key=True)
    TenantId = Column(String)
    StrategyId = Column(BigInteger)
    StrategyName = Column(String)
    StartDate = Column(DateTime)
    EndDate = Column(DateTime)
    ScheduleType = Column(String)
    ScheduleValue = Column(String)
    CreatedAt = Column(DateTime)
    CreatedUserId = Column(BigInteger)
    UpdatedAt = Column(DateTime)
    UpdatedUserId = Column(BigInteger)   
    Status = Column(Integer)
    SegmentId = Column(Integer)
    IsDelete = Column(Integer)
    StrategyTypeId = Column(Integer)
    TimeZone = Column(String)
    StartDateUTC = Column(DateTime)
    EndDateUTC = Column(DateTime)
    parent_startegy_id = Column(String, name='parent_startegy_id')  # 如果数据库字段名不同，在这里指定
    homologous_coupon_id = Column(String, name='homologous_coupon_id')  # 如果数据库字段名不同，在这里指定
    BindEnterpriseWeChatId = Column(String)
    ReceiveMode = Column(Integer)



    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}