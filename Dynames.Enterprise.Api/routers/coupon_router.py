from fastapi import APIRouter,Request
from services.coupon_service import CouponService
from models.input.coupon_input import CouponCreateRequest
from models.input.coupon_input import CouponUpdateRequest
from models.input.coupon_input import CouponStatusRequest


BASE_DIR = "./"
router = APIRouter()

from loguru import logger

couponService = CouponService()
@router.api_route(
    "/dynames/v1/coupon/getCouponList",
    methods=["OPTIONS", "GET"],
    tags=["coupon"],
)
async def getCouponListRouter(tenantId, coupon_id = None, coupon_name = None, coupon_type = None, curPage = 1, pageSize = 10):
    logger.info(f"get request:/dynames/v1/coupon/getCouponList")
    resp = couponService.get_coupon_list(tenantId, coupon_id , coupon_name , coupon_type , curPage , pageSize)
    return resp

@router.api_route(
    "/dynames/v1/coupon/getCouponOptionList",
    methods=["OPTIONS", "GET"],
    tags=["coupon"],
)
async def getCouponListRouter(request:Request):
    logger.info(f"get request:/dynames/v1/coupon/getCouponOptionList")
    tenantId = request.state.tenantId
    resp = couponService.get_coupon_option_list(tenantId)
    return resp


@router.api_route(
    "/dynames/v1/coupon/createCoupon",
    methods=["OPTIONS", "POST"],
    tags=["coupon"]
)
async def createCouponRouter(
        createCouponRequest: CouponCreateRequest,
        request: Request,
):
    tenantId = request.state.tenantId
    logger.info(f"post request:/dynames/v1/coupon/createCoupon")
    resp = couponService.create_coupon(tenantId, createCouponRequest)
    return resp

@router.api_route(
    "/dynames/v1/coupon/updateCoupon",
        methods=["OPTIONS", "POST"],
    tags=["coupon"]
)
async def updateCouponRouter(
        updateCouponRequest: CouponUpdateRequest,
        request: Request,
        ):
    tenantId = request.state.tenantId
    coupon_id = updateCouponRequest.coupon_id
    logger.info(f"put request:/dynames/v1/coupon/updateCoupon")
    resp = couponService.update_coupon(tenantId, coupon_id, updateCouponRequest)
    return resp


@router.api_route(
    "/dynames/v1/coupon/toggleCouponStatus",
        methods=["OPTIONS", "POST"],
    tags=["coupon"]
)
async def toggleCouponStatusRouter(
        toggleCouponStatusRequest: CouponStatusRequest,
        request: Request,
):
    tenantId = request.state.tenantId
    coupon_id = toggleCouponStatusRequest.coupon_id
    status = toggleCouponStatusRequest.status
    logger.info(f"put request:/dynames/v1/coupon/toggleCouponStatus")
    resp = couponService.toggle_coupon_status(tenantId, coupon_id, status)
    return resp


