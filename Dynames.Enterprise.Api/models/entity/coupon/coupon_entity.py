from sqlalchemy import (
    BigInteger,
    String,
    Integer,
    DateTime,
    Column
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
class CouponEntity(Base):
    __tablename__ = "Coupon"

    Id = Column(BigInteger, primary_key=True, autoincrement=True)
    CouponId = Column(String(50), nullable=False)
    TenantId = Column(String(100))
    CouponName = Column(String(100), nullable=False)
    CouponType = Column(String(50))
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    Status = Column(Integer)
    IsDelete = Column(Integer)
    CouponStartDate = Column(String(100))
    CouponEndDate = Column(String(100))