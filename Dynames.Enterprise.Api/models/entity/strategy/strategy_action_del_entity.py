from sqlalchemy import Column, Integer, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()


class StrategyActionDelEntity(Base):
    __tablename__ = 'StrategyActionDel'
    
    Id = Column(BigInteger, primary_key=True)
    Sid = Column(BigInteger)
    TenantId = Column(String)
    ActionId = Column(BigInteger)
    StrategyId = Column(BigInteger)
    ActionType = Column(String)
    ActionName = Column(String)
    ChannelName = Column(String)
    ContentType = Column(String)
    DetailId = Column(String)
    DetailName = Column(String)
    PushTime = Column(String)
    CreatedUserId = Column(BigInteger)
    CreatedAt = Column(DateTime, nullable=True)
    UpdatedUserId = Column(BigInteger)
    UpdatedAt = Column(DateTime, nullable=True)
    Status = Column(Integer)
    Coupons= Column(String)
    ChannelName= Column(String)
    AccountId= Column(String)
    DelUserId= Column(BigInteger)
    ReissueAction = Column(String)
    SendType = Column(String)

