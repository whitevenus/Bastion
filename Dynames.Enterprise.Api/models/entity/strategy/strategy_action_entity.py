from sqlalchemy import Column, Integer, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()

class StrategyActionEntity(Base):
    __tablename__ = 'StrategyAction'
    
    Id = Column(BigInteger, primary_key=True)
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
    ReissueAction = Column(String) 
    SendType = Column(String)

