
from sqlalchemy import Column, Integer, String, Date, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
from sqlalchemy import SmallInteger, TIMESTAMP
from datetime import datetime, date
from sqlalchemy import UniqueConstraint
from sqlalchemy import Text, Numeric
from sqlalchemy import VARCHAR
from sqlalchemy import func
import json
# models/ck/strategy_ext_ck.py
from dataclasses import dataclass, asdict,field
from datetime import datetime
Base = declarative_base()

class MemberMessageTemplate(Base):
    __tablename__ = "member_message_template"
    __table_args__ = {"schema": "public"}  # 可选 schema
    id            = Column(BigInteger, primary_key=True)
    member_id     = Column(String(60),    primary_key=True)
    channel       = Column(SmallInteger,  primary_key=True)
    template_id   = Column(String(600),   primary_key=True)
    open_id       = Column(String(150),   nullable=False)
    app_id        = Column(String(150))
    partner_id    = Column(String(60))
    mobile        = Column(String(60),    nullable=False)
    template_type = Column(String(192))
    count         = Column(Integer)
    ext           = Column(String(300))
    create_time   = Column(TIMESTAMP)
    update_time   = Column(TIMESTAMP)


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
    md5 = Column(String, nullable=True)
    SendType = Column(String,nullable=True)


    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    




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
    TimeZone = Column(String)
    StartDateUTC = Column(DateTime)
    EndDateUTC = Column(DateTime)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

class StrategyActionEntity(Base):
    __tablename__ = 'StrategyAction'
    
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ActionId = Column(BigInteger)
    StrategyId = Column(BigInteger)
    ActionType = Column(String)
    ActionName = Column(String)
    ContentType = Column(String)
    DetailId = Column(String)
    DetailName = Column(String)
    PushTime = Column(String)
    CreatedUserId = Column(BigInteger)
    CreatedAt = Column(DateTime, nullable=True)
    UpdatedUserId = Column(BigInteger)
    UpdatedAt = Column(DateTime, nullable=True)
    Status = Column(Integer)
    ReissueAction = Column(String)
    SendType = Column(String,nullable=True)


class WechatAccessTokenEntity(Base):
    __tablename__ = "WXAccessToken"

    id         = Column(BigInteger, primary_key=True, autoincrement=True)
    app_id    = Column(String(64), unique=True, nullable=False)
    token      = Column(String(512), nullable=False)
    expires_at = Column(BigInteger, nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class StrategyTypeEntity(Base):
    __tablename__ = 'StrategyType'
    
    Id = Column(Integer, primary_key=True)
    TenantId = Column(String)
    LevelName = Column(String)
    ParentId = Column(Integer)
    Level = Column(Integer)
    CreatedAt = Column(DateTime, nullable=True)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    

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
    OnlyPushGroup=Column(Integer)
    DeduplicateWithOtherStrategy=Column(Integer)
    DailySmsLimit=Column(Integer)
    ItemRecall=Column(Integer)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    StrategyName=Column(VARCHAR)



    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    


class PushEmailRecordEntity(Base):
    __tablename__ = 'PushEmailRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(BigInteger)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(String)
    CreatedAt = Column(DateTime)
    BatchId = Column(Integer)


class PushSMSRecordEntity(Base):
    __tablename__ = 'PushSMSRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(BigInteger)
    RequestBody = Column(String)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(String)
    CreatedAt = Column(DateTime)
    BatchId = Column(Integer)
    FailedBody = Column(String)

class PushAPPRecordEntity(Base):
    __tablename__ = 'PushAppRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(BigInteger)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(String)
    CreatedAt = Column(DateTime)
    QueueBody = Column(String)

class PushRGMRecordEntity(Base):
    __tablename__ = 'PushRGMRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(String)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(Integer)
    BatchId = Column(Integer)
    CreatedAt = Column(DateTime)

class WXSubscribeRecordEntity(Base):
    __tablename__ = 'PushWXSubscribeRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(BigInteger)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    RequestBody = Column(String)
    Status = Column(Integer)
    CreatedAt = Column(DateTime)
    BatchId = Column(Integer)



class PushCouponRecordEntity(Base):
    __tablename__ = 'PushCouponRecord'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ScheduleId = Column(BigInteger)
    PushRecordId = Column(BigInteger)
    ResponseBody = Column(String)
    ResponseStatus = Column(String)
    Status = Column(Integer)
    CreatedAt = Column(DateTime)
    BatchId = Column(Integer)
    


class ContentAllEntity(Base):
    """
    对应表：public."ContentAll"
    """
    __tablename__ = "ContentAll"
    __table_args__ = (
        UniqueConstraint("TenantId", "ContentId", name="contentall_unique"),
        {"schema": "public"},
    )

    # ─────────────────── 字段定义 ────────────────────
    Id            = Column(BigInteger, primary_key=True, autoincrement=True)
    TenantId      = Column(String(100), nullable=False)
    ContentId     = Column(String(100), nullable=False)
    ContentName  = Column(String(100))
    Content       = Column(Text)
    Type          = Column(String(100))
    Link          = Column(String(100))
    ChannelId     = Column(BigInteger)
    StartDate    = Column(String(100))
    EndDate      = Column(String(100))
    Status       = Column(Integer)
    CreatedUserId = Column(BigInteger)
    CreatedAt    = Column(default=func.now())          # server_default 也可
    UpdatedAt    = Column()
    UpdatedUserId = Column(BigInteger)
    IsDelete     = Column(Integer, default=0)
    ImageUrl      = Column(String(200))
    MediaId     = Column(String(255))  # 用于存储 WeCom 的 media_id
    ContentType     = Column(String(100))  # 文案类型
    ContentValue    = Column(String(255))  # 文案类型
    LinkImgUrl  = Column(String(255))  # 图片链接
    MsgType  = Column(String(100))  # 发送类型
    MinHeadImg  = Column(String(255))  # 小程序头像

    

    # ─────────────────── 实用方法(可选) ────────────────
    def __repr__(self) -> str:
        return (
            f"<ContentAllEntity(Id={self.Id!r}, TenantId={self.TenantId!r}, "
            f"ContentId={self.ContentId!r}, ContentName={self.ContentName!r})>"
        )
    
class ContentTemplateEntity(Base):
    __tablename__ = 'ContentTemplate'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    TemplateId = Column(BigInteger)
    TemplateName = Column(String)
    TemplateContent = Column(String)

class ChannelEntity(Base):
    __tablename__ = 'Channel'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    ChannelId = Column(BigInteger)
    ChannelName = Column(String)

class TenantEntity(Base):
    __tablename__ = 'Tenant'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    RegisterEmail = Column(String)
    CompanyName = Column(String)
    CompanyDesc = Column(String)
    CompanyLogo = Column(String)
    CompanyAddress = Column(String)
    CompanyWebsite = Column(String)
    CkDb = Column(String)
    Domain = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(String)
    IsDelete = Column(String)
    TimeZone = Column(String)


class MemberExternalMapping(Base):
    __tablename__ = 'MemberExternalMapping'
    Id = Column(BigInteger, primary_key=True)
    MemberId = Column(String)
    UnionId = Column(String)
    ExternalUserId = Column(String)



class MemberExternalMappingManually(Base):
    __tablename__ = 'MemberExternalMappingManually'
    Id = Column(BigInteger, primary_key=True)
    MemberId = Column(String)
    UnionId = Column(String)
    ExternalUserId = Column(String)
    Name = Column(String)
    Sender = Column(String)
    Status = Column(Integer)


class JobsSyncScheduleEntity(Base):
    __tablename__ = 'JobsSyncSchedule'
 
    job_date = Column(Date, primary_key=True)
    strategy_status = Column(SmallInteger, nullable=False, default=0)
    segment_status = Column(SmallInteger, nullable=False, default=0)


class UserSegmentEntity(Base):
    __tablename__ = 'UserSegment'
    
    Id = Column(BigInteger, primary_key=True)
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

    

@dataclass
class StrategyExtCKRow:
    StrategyId: int
    StrategyName:str
    Condition: str = ""

    CouponId: int = 0

    InsertIntoAvoidTable: int = 0
    ExcludeFromAvoidTable: int = 0
    PriorityAdjustment: str = ""
    PriorityRank: int = 0
    StrategyTrackingPeriod: int = 0
    ControlRate: float = 0.0

    IfApp: int = 0
    IfSms: int = 0
    IfRgm: int = 0
    IfWx: int = 0
    IfEmail: int = 0
    if_miniprogram: int = 0

    OnlyPushGroup: int = 0
    DeduplicateWithOtherStrategy: int = 0
    DailySmsLimit: int = 0
    ItemRecall: int = 0

    CreatedAt: datetime = field(default_factory=datetime.now)
    UpdatedAt: datetime = field(default_factory=datetime.now)
    dt: date = field(default_factory=lambda: datetime.now().date())
    md5: str=""

    def to_ck_dict(self):
        """转成 driver 可直接用的字典 / OrderedDict（按列顺序）"""
        return asdict(self)
