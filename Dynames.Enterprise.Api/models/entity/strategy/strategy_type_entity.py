from sqlalchemy import Column, Integer, String, Date, DateTime,Time
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()

class StrategyTypeEntity(Base):
    __tablename__ = 'StrategyType'
    
    Id = Column(Integer, primary_key=True)
    TenantId = Column(String)
    LevelName = Column(String)
    ParentId = Column(Integer)
    level = Column(Integer)
    CreatedAt = Column(DateTime, nullable=True)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}