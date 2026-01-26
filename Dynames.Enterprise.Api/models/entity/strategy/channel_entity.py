from sqlalchemy import Column, Integer, String, Date, DateTime, Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger

Base = declarative_base()


class ChannelEntity(Base):
    __tablename__ = 'Channel'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ChannelId = Column(BigInteger)
    ChannelName = Column(String)
    ActionType = Column(Integer)
    CreatedAt = Column(DateTime, nullable=True)

