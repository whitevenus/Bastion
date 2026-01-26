from sqlalchemy import Column, Integer, String, Date, DateTime, Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger

Base = declarative_base()


class ScheduleInstanceEntity(Base):
    __tablename__ = 'ScheduleInstance'

    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    StrategyId = Column(BigInteger)
    ActionId = Column(BigInteger)
    ActionType = Column(String, nullable=True)
    TargetTime = Column(DateTime, nullable=True)
    TriggerTime = Column(DateTime, nullable=True)
    FinishTime = Column(DateTime, nullable=True)
    Status = Column(Integer, nullable=True)
    CreatedAt = Column(DateTime, nullable=True)
    PushDate = Column(Date, nullable=True)
    PushTime = Column(String, nullable=True)
    TargetTimeUTC = Column(DateTime, nullable=True)
    TimeZone = Column(String, nullable=True)
