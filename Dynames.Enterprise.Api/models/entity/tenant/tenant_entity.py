from sqlalchemy import Column, Integer, String, Date, DateTime, Time,Boolean
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger

Base = declarative_base()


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
    IsWechatAPISubscription = Column(Boolean, default=True)
    IsWechatAPIOfficial = Column(Boolean, default=True)