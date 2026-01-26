from sqlalchemy import Column, Integer, String, Date, DateTime, Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger

Base = declarative_base()


class PushSMSRecordEntity(Base):
    __tablename__ = 'PushSMSRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(Integer)
    CreatedAt = Column(DateTime, nullable=True)
    QueueBody = Column(String)
