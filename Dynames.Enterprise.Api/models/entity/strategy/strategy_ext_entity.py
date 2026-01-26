from sqlalchemy import Column, Integer, String, Date, DateTime, Time, Text, VARCHAR, Numeric
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()


class StrategyExtEntity(Base):
    __tablename__ = 'StrategyExt'
    Id = Column(Integer, primary_key=True)
    StrategyId = Column(BigInteger)
    Constraint=Column(Text)
    CouponId=Column(VARCHAR)
    InsertIntoAvoidTable=Column(Integer)
    ExcludeFromAvoidTable=Column(Integer)
    PriorityAdjustment=Column(VARCHAR)
    PriorityRank = Column(Integer)
    StrategyTrackingPeriod=Column(Integer)
    ControlRate=Column(Numeric)
    IfApp=Column(Integer)
    IfSms=Column(Integer)
    IfRgm=Column(Integer)
    IfWx=Column(Integer)
    IfEmail=Column(Integer)
    IfMiniprogram=Column(Integer)
    IfQw=Column(Integer)
    OnlyPushGroup=Column(Integer)
    DeduplicateWithOtherStrategy=Column(Integer)
    DailySmsLimit=Column(Integer)
    ItemRecall=Column(Integer)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    StrategyName=Column(VARCHAR)
    parent_startegy_id = Column(VARCHAR)
    homologous_coupon_id = Column(VARCHAR)
    BindEnterpriseWeChatId = Column(VARCHAR)
    ReceiveMode = Column(Integer)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}