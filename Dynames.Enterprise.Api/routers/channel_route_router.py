from fastapi import APIRouter, Request, Query, Body
from models.input.channel_route_input import (
    ChannelRouteCreateInput, ChannelRouteUpdateInput,
    ChannelRouteQueryInput, ChannelRouteTestInput, ChannelHealthCheckInput
)
from models.response import RespData
from services.channel_route_service import ChannelRouteService
from loguru import logger

router = APIRouter(prefix="/dynames/v1/system/channelRoute", tags=["渠道路由"])


@router.get("/list")
async def getChannelRouteListRouter(
    tenantId: str = Query(..., description="租户ID"),
    page: int = Query(1, description="页码"),
    pageSize: int = Query(10, description="每页数量"),
    enabled: bool = Query(None, description="是否启用")
):
    """获取渠道路由列表"""
    try:
        query_input = ChannelRouteQueryInput(
            tenantId=tenantId,
            page=page,
            pageSize=pageSize,
            enabled=enabled
        )
        service = ChannelRouteService()
        return service.get_channel_route_list(query_input)
    except Exception as e:
        logger.error(f"Error in getChannelRouteListRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取渠道路由列表失败: {str(e)}")


@router.post("/create")
async def createChannelRouteRouter(route_input: ChannelRouteCreateInput):
    """创建渠道路由"""
    try:
        service = ChannelRouteService()
        return service.create_channel_route(route_input)
    except Exception as e:
        logger.error(f"Error in createChannelRouteRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"创建渠道路由失败: {str(e)}")


@router.post("/update")
async def updateChannelRouteRouter(update_input: ChannelRouteUpdateInput):
    """更新渠道路由"""
    try:
        service = ChannelRouteService()
        return service.update_channel_route(update_input)
    except Exception as e:
        logger.error(f"Error in updateChannelRouteRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"更新渠道路由失败: {str(e)}")


@router.post("/delete")
async def deleteChannelRouteRouter(
    routeId: int = Body(..., description="路由ID"),
    tenantId: str = Body(..., description="租户ID")
):
    """删除渠道路由"""
    try:
        service = ChannelRouteService()
        return service.delete_channel_route(routeId, tenantId)
    except Exception as e:
        logger.error(f"Error in deleteChannelRouteRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"删除渠道路由失败: {str(e)}")


@router.post("/test")
async def testChannelRouteRouter(test_input: ChannelRouteTestInput):
    """测试渠道路由"""
    try:
        service = ChannelRouteService()
        return service.test_channel_route(test_input)
    except Exception as e:
        logger.error(f"Error in testChannelRouteRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"测试渠道路由失败: {str(e)}")


@router.get("/health")
async def checkChannelHealthRouter(
    channelId: int = Query(..., description="渠道ID"),
    tenantId: str = Query(..., description="租户ID")
):
    """检查渠道健康状态"""
    try:
        health_input = ChannelHealthCheckInput(
            channelId=channelId,
            tenantId=tenantId
        )
        service = ChannelRouteService()
        return service.check_channel_health(health_input)
    except Exception as e:
        logger.error(f"Error in checkChannelHealthRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"检查渠道健康状态失败: {str(e)}")

