# -*- coding: utf-8 -*-
from fastapi import APIRouter, Request
from typing import Optional
from loguru import logger
from services.conversion_effect_service import ConversionEffectService
from models.response import RespData

router = APIRouter()
conversionService = ConversionEffectService()


@router.api_route(
    "/dynames/v1/conversion/getKpiData",
    methods=["OPTIONS", "GET"],
    tags=["Conversion"]
)
async def getKpiDataRouter(
    request: Request,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    channel: Optional[str] = None,
    includeControlGroup: bool = False
):
    """
    获取KPI数据
    
    参数:
    - startDate: 开始日期，格式: YYYY-MM-DD，默认: 7天前
    - endDate: 结束日期，格式: YYYY-MM-DD，默认: 今天
    - channel: 渠道筛选: sms, app_push, wechat, wecom, email，不传表示全部
    """
    logger.info(f"get request:/dynames/v1/conversion/getKpiData, startDate={startDate}, endDate={endDate}, channel={channel}, includeControlGroup={includeControlGroup}")
    resp = conversionService.get_kpi_data(
        start_date=startDate,
        end_date=endDate,
        channel=channel,
        include_control_group=includeControlGroup
    )
    return resp


@router.api_route(
    "/dynames/v1/conversion/getTableData",
    methods=["OPTIONS", "GET"],
    tags=["Conversion"]
)
async def getTableDataRouter(
    request: Request,
    current: int = 1,
    pageSize: int = 10,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    channel: Optional[str] = None,
    searchKeyword: Optional[str] = None,
    viewMode: Optional[str] = None,
    includeControlGroup: bool = False
):
    """
    获取表格数据
    
    参数:
    - current: 当前页码，默认: 1
    - pageSize: 每页数量，默认: 10
    - startDate: 开始日期，格式: YYYY-MM-DD
    - endDate: 结束日期，格式: YYYY-MM-DD
    - channel: 渠道筛选
    - searchKeyword: 策略名称搜索关键词
    - viewMode: 视图模式: all(全部), 7days(最近7天), range(按范围)
    """
    logger.info(
        f"get request:/dynames/v1/conversion/getTableData, "
        f"current={current}, pageSize={pageSize}, startDate={startDate}, "
        f"endDate={endDate}, channel={channel}, searchKeyword={searchKeyword}, viewMode={viewMode}, includeControlGroup={includeControlGroup}"
    )
    resp = conversionService.get_table_data(
        current=current,
        page_size=pageSize,
        start_date=startDate,
        end_date=endDate,
        channel=channel,
        search_keyword=searchKeyword,
        view_mode=viewMode,
        include_control_group=includeControlGroup
    )
    return resp


@router.api_route(
    "/dynames/v1/conversion/getChannelOptions",
    methods=["OPTIONS", "GET"],
    tags=["Conversion"]
)
async def getChannelOptionsRouter(request: Request):
    """
    获取渠道选项
    """
    logger.info(f"get request:/dynames/v1/conversion/getChannelOptions")
    resp = conversionService.get_channel_options()
    return resp


@router.api_route(
    "/dynames/v1/conversion/syncKpiFromDetail",
    methods=["OPTIONS", "POST"],
    tags=["Conversion"]
)
async def syncKpiFromDetailRouter(
    request: Request,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None
):
    """
    从 conversionEffectDetail 同步数据到 conversionEffectKpi
    
    参数:
    - startDate: 开始日期，格式: YYYY-MM-DD，不传则同步所有数据
    - endDate: 结束日期，格式: YYYY-MM-DD，不传则同步所有数据
    """
    logger.info(
        f"post request:/dynames/v1/conversion/syncKpiFromDetail, "
        f"startDate={startDate}, endDate={endDate}"
    )
    resp = conversionService.sync_kpi_from_detail(
        start_date=startDate,
        end_date=endDate
    )
    return resp

