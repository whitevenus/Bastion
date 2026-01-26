import json

from pydantic import BaseModel
from typing import Optional,List
from models.entity.coupon.coupon_entity import CouponEntity
from lib.utils.date_util import DateUtils


class CouponView(BaseModel):
    coupon_name: str
    coupon_id: str
    coupon_type: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    status: Optional[int] = 0          # ← keep it an int if the DB uses 0/1
    coupon_start_date: Optional[str] = None
    coupon_end_date: Optional[str] = None
    link: Optional[str] = None

    
    @classmethod
    def toViewObj(cls, entity: CouponEntity):


        createTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.CreatedAt)
        updateTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.UpdatedAt)


        return cls(
            coupon_name=entity.CouponName,
            coupon_id=entity.CouponId,
            coupon_type=entity.CouponType,
            created_at=createTime,
            updated_at=updateTime,
            link='',
            status=entity.Status,
            coupon_start_date=entity.CouponStartDate,
            coupon_end_date=entity.CouponEndDate
        )
    

    @classmethod
    def toViewList(cls, entity_list:List[CouponEntity]):
        
        view_list = []
        for entity in entity_list:
           
            create_time = (
                DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.CreatedAt)
                if entity.CreatedAt else None
            )
           
          
           
            coupon_list = cls(
                coupon_name=entity.CouponName,
                coupon_id=entity.CouponId,
                coupon_type=entity.CouponType,
                created_at=create_time,
                link='',
                status=entity.Status,
                coupon_start_date=entity.CouponStartDate,
                coupon_end_date=entity.CouponEndDate
                # event_principle_info=event_principle_info
            )
            view_list.append(coupon_list)
        return view_list

    @staticmethod
    def toDetailView(coupon: CouponEntity) -> dict:
        """返回详细的优惠券信息（用于新增/编辑后的返回）"""
        return {
            "coupon_id": coupon.CouponId,
            "coupon_name": coupon.CouponName,
            "coupon_type": coupon.CouponType,
            "status": coupon.Status,
            "coupon_start_date": coupon.CouponStartDate,
            "coupon_end_date": coupon.CouponEndDate,
            "created_at": coupon.CreatedAt.isoformat() if coupon.CreatedAt else None,
            "updated_at": coupon.UpdatedAt.isoformat() if coupon.UpdatedAt else None
        }

    


