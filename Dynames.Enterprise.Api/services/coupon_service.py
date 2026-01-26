from lib.db.pg_orm import postgres_utils
from models.entity.coupon.coupon_entity import CouponEntity
from models.input.coupon_input import CouponCreateRequest
from models.input.coupon_input import CouponUpdateRequest
from loguru import logger

from models.response import RespData
from models.view.coupon_view import CouponView

from datetime import date, datetime


class CouponService:
    def __init__(self):
        super().__init__()
        self.conn = postgres_utils

    def get_coupon_option_list(self,tenantId):
 
        logger.info("Getting coupon list ...")
       
        today_str = date.today().strftime("%Y-%m-%d") 
        try:
            with self.conn.Session() as session:

                condition = [CouponEntity.TenantId == tenantId, 
                             CouponEntity.IsDelete == 0,
                             CouponEntity.Status == 1,
                          
                             CouponEntity.CouponStartDate <= today_str,
                             CouponEntity.CouponEndDate   >= today_str
                             ]

                rows = self.conn.filter(CouponEntity, condition)
               
                #rows = [row.__dict__ for row in rows]
                # Convert the rows to the appropriate view format
                resp = CouponView.toViewList(rows)
                return RespData().success(data=resp)
             
               
                
              
        except Exception as e:
            logger.error(f"Error occurred while fetching coupon list: {str(e)}")
            
            return RespData().fail(errorCode='500', errorMessage='Error occurred while fetching coupon list')
        

    def get_coupon_list(self,tenantId, coupon_id = None, coupon_name = None, coupon_type = None, curPage = 1, pageSize = 10):
        resp = RespData()
        logger.info("Getting coupon list ...")
        try:
            with self.conn.Session() as session:

                condition = [CouponEntity.TenantId == tenantId, 
                             CouponEntity.IsDelete != 1
                             ]
                
                if coupon_id:
                    condition.append(CouponEntity.ContentId==coupon_id)
                if coupon_name:
                    condition.append(CouponEntity.CouponName==coupon_name)
                if coupon_type:
                    condition.append(CouponEntity.CouponType==coupon_type)

             
                total = self.conn.count(CouponEntity, condition)
        
                coupons = self.conn.filter_paged(CouponEntity, int(curPage), int(pageSize), CouponEntity.CreatedAt.desc(), condition)
                
              
               

                # 转换为所需的字典格式
                coupon_list = [
                    CouponView.toViewObj(coupon)
                    for coupon in coupons
                ]

                resp=resp.pagination(coupon_list, curPage, pageSize, total)
                logger.info(f"Constructed coupon list with {len(coupon_list)} entries")
                return resp
                
              
        except Exception as e:
            logger.error(f"Error occurred while fetching coupon list: {str(e)}")
            raise

    def create_coupon(self, tenantId: str, request: CouponCreateRequest):
        logger.info("Creating new coupon ...")
        try:
            # 检查优惠券ID是否已存在
            existing_coupon = self.conn.get_one(CouponEntity, [
                CouponEntity.CouponId == request.coupon_id,
                CouponEntity.TenantId == tenantId,
                CouponEntity.IsDelete != 1
            ])

            if existing_coupon:
                return RespData().fail(errorCode='500', errorMessage=f"优惠券 {request.coupon_id} 已存在")

            # 创建新的优惠券实体
            new_coupon = CouponEntity(
                CouponId=request.coupon_id,
                TenantId=tenantId,
                CouponName=request.coupon_name,
                CouponType=request.coupon_type,
                CreatedAt=datetime.now(),
                UpdatedAt=datetime.now(),
                Status=request.status or 1,  # 使用请求中的状态或默认值
                IsDelete=0,
                CouponStartDate=request.coupon_start_date,
                CouponEndDate=request.coupon_end_date
            )

            # 保存到数据库
            self.conn.insert(new_coupon)

            logger.info(f"Successfully created coupon: {request.coupon_id}")
            return RespData().success(data='优惠券创建成功')

        except Exception as e:
            return RespData().fail(errorCode='500', errorMessage=f"优惠券创建失败")

    def update_coupon(self, tenantId: str, coupon_id: str, request: CouponUpdateRequest):
        logger.info(f"Updating coupon: {coupon_id}")
        try:
            # 查找要更新的优惠券
            coupon = self.conn.get_one(CouponEntity, [
                CouponEntity.CouponId == coupon_id,
                CouponEntity.TenantId == tenantId,
                CouponEntity.IsDelete != 1
            ])

            if not coupon:
                return RespData().fail(errorCode='500', errorMessage=f"优惠券 {coupon_id} 不存在")

            # 直接更新实体对象的字段（不要用update_data字典）
            if request.coupon_name is not None:
                coupon.CouponName = request.coupon_name
            if request.coupon_type is not None:
                coupon.CouponType = request.coupon_type
            if request.coupon_start_date is not None:
                coupon.CouponStartDate = request.coupon_start_date
            if request.coupon_end_date is not None:
                coupon.CouponEndDate = request.coupon_end_date
            if request.status is not None:
                coupon.Status = request.status

            # 设置更新时间
            coupon.UpdatedAt = datetime.now()

            # 执行更新 - 正确的调用方式：只传实体对象
            self.conn.update(coupon)
            logger.info(f"Successfully updated coupon: {coupon_id}")
            return RespData().success(data='Update successful')

        except Exception as e:
            logger.error(f"Error occurred while updating coupon: {str(e)}")
            return RespData().fail(errorCode='500', errorMessage=f"优惠券更新失败")

    def toggle_coupon_status(self, tenantId: str, coupon_id: str, status: int):
        """切换优惠券状态"""
        status_text = "启用" if status == 1 else "禁用"
        logger.info(f"{status_text}优惠券: {coupon_id}")

        try:
            # 查找优惠券
            coupon = self.conn.get_one(CouponEntity, [
                CouponEntity.CouponId == coupon_id,
                CouponEntity.TenantId == tenantId,
                CouponEntity.IsDelete != 1
            ])

            if not coupon:
                return RespData().fail(errorCode='500', errorMessage=f"优惠券 {coupon_id} 不存在")

            # 更新状态 - 直接修改实体对象
            coupon.Status = status
            coupon.UpdatedAt = datetime.now()
            # 执行更新 - 正确的调用方式
            self.conn.update(coupon)
            logger.info(f"Successfully {status_text} coupon: {coupon_id}")
            return RespData().success(data='Update successful')

        except Exception as e:
            logger.error(f"Error occurred while {status_text} coupon: {str(e)}")
            return RespData().fail(errorCode='500', errorMessage=f"优惠券状态更新失败")

   




if __name__ == '__main__':
    coupon=CouponService().get_coupon_list()