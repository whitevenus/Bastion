from pydantic import BaseModel,Field
from typing import Optional
from typing import Literal
class CouponInput(BaseModel):
    coupon_id: str = None
    tenantId: str
    coupon_name: str = None
    coupon_type: str = None
    curPage: int = 1
    pageSize: int = 10


class CouponCreateRequest(BaseModel):
    coupon_id: str = Field(..., min_length=1, max_length=50, description="优惠券ID")
    coupon_name: str = Field(..., min_length=1, max_length=100, description="优惠券名称")
    coupon_type: Optional[str] = Field(None, max_length=50, description="优惠券类型")
    coupon_start_date: Optional[str] = Field(None, max_length=100, description="开始日期")
    coupon_end_date: Optional[str] = Field(None, max_length=100, description="结束日期")
    status: Optional[int] = Field(default=1, description="状态：0-禁用，1-启用")

class CouponUpdateRequest(BaseModel):
    coupon_id: str = Field(..., min_length=1, max_length=50, description="优惠券ID")
    coupon_name: Optional[str] = Field(None, min_length=1, max_length=100, description="优惠券名称")
    coupon_type: Optional[str] = Field(None, max_length=50, description="优惠券类型")
    coupon_start_date: Optional[str] = Field(None, max_length=100, description="开始日期")
    coupon_end_date: Optional[str] = Field(None, max_length=100, description="结束日期")
    status: Optional[int] = Field(None, description="状态：0-禁用，1-启用")

class CouponStatusRequest(BaseModel):
    coupon_id: str = Field(..., min_length=1, max_length=50, description="优惠券ID")
    status: Literal[0, 1] = Field(..., description="状态：0-禁用，1-启用")
 