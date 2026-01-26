from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import StreamingResponse
import os
from urllib.parse import quote
from typing import Optional

BASE_DIR = "./"
router = APIRouter()

from services.strategy_service import StrategyService
from models.input.strategy_input import StrategyInput,StrategyActionInput,StrategyCopy,CreateSmartSms
from models.response import RespData

from loguru import logger  
from fastapi import Request
strategyService = StrategyService()




@router.api_route( "/dynames/v1/strategy/getStrategyList", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def getStrategyListRouter(
    request: Request,
    tabName: str = None,
    strategyId: int = None,
    strategyName: str = None,
    curPage: int = 1,
    pageSize: int = 10,
):
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/strategy/getStrategyList")
    resp = strategyService.get_strategy_list(
       tenantId, tabName, strategyId, strategyName, curPage, pageSize
    )

    return resp



@router.api_route("/dynames/v1/strategy/createStrategy",methods=["OPTIONS", "POST"],    tags=["Strategy"])
async def createStrategyRouter(item:StrategyInput,request: Request):
    tenantId = request.state.tenantId
    userId = request.state.userId
    StrategyTypeId = request.state.userId
    logger.info(f"get request:/dynames/v1/strategy/createStrategy")
    resp = strategyService.create_strategy(item,tenantId,userId,StrategyTypeId)

    return resp

@router.api_route("/dynames/v1/strategy/updStrategy",methods=["OPTIONS", "POST"],    tags=["Strategy"])
async def updStrategyRouter(item:StrategyInput,request: Request):
    tenantId = request.state.tenantId
    userId = request.state.userId
    strategy_id = item.strategy_id
    logger.info(f"get request:/dynames/v1/strategy/updStrategy")
    resp = strategyService.update_strategy(item,tenantId,userId,strategy_id)

    return resp


@router.api_route("/dynames/v1/strategy/delStrategyById",methods=["OPTIONS", "POST"],    tags=["Strategy"])
async def delStrategyActionByIdRouter(id:int,request: Request):
    tenantId = request.state.tenantId
    userId = request.state.userId
    logger.info(f"get request:/dynames/v1/strategy/delStrategyById,{tenantId},{userId}")
    resp = strategyService.del_strategy_by_id(id,tenantId,userId)

    return resp

@router.api_route("/dynames/v1/strategy/createStrategyAction",methods=["OPTIONS", "POST"],    tags=["Strategy"])
async def createStrategyActionRouter(item:StrategyActionInput,request: Request):
    tenantId = request.state.tenantId
    userId = request.state.userId
    logger.info(f"get request:/dynames/v1/strategy/createStrategyAction")
    resp = strategyService.create_strategy_action(item,tenantId,userId)

    return resp

@router.api_route("/dynames/v1/strategy/getAllStrategyActionList",methods=["OPTIONS", "GET"],    tags=["Strategy"])
async def getAllStrategyActionListRouter(strategy_id:int,request: Request):
    tenantId = request.state.tenantId
   
    logger.info(f"get request:/dynames/v1/strategy/getAllStrategyActionList")
    resp = strategyService.get_all_strategy_action(strategy_id,tenantId)

    return resp


@router.api_route("/dynames/v1/strategy/delStrategyActionById",methods=["OPTIONS", "POST"],    tags=["Strategy"])
async def delStrategyActionByIdRouter(item: StrategyActionInput, request: Request):
    tenantId = request.state.tenantId
    userId = request.state.userId
    logger.info(f"get request:/dynames/v1/strategy/getAllStrategyActionList")
    resp = strategyService.del_strategy_action_by_id(item.id,tenantId,userId)

    return resp

@router.api_route("/dynames/v1/strategy/CopyStrategy", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def copyStrategyRouter(
    item:StrategyCopy,
    request: Request,
):
    strategy_id = item.strategy_id
    strategy_name = item.strategy_name
    # userId = request.state.userId
    logger.info(f"get request:/dynames/v1/strategy/copyStrategy")
    resp = strategyService.copy_strategy(strategy_id, strategy_name)

    return resp

@router.api_route("/dynames/v1/strategy/createSmartSmsStrategy", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def CreateSmartSmsStrategy(
    item:CreateSmartSms,
    request: Request,
):
    logger.info(f"get request:/dynames/v1/strategy/createSmartSmsStrategy")
    resp = strategyService.create_smart_sms_strategy(item)
    return resp

@router.api_route("/dynames/v1/strategy/getAllStrategyNamesAndIds", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def getAllStrategyNamesAndIdsRouter(request: Request):
    """
    获取所有策略的名称和ID（不分页）
    返回格式:
    [
        {
            "strategy_id": 123,
            "strategy_name": "策略名称"
        },
        ...
    ]
    """
    tenantId = request.state.tenantId
    logger.info(f"get request:/dynames/v1/strategy/getAllStrategyNamesAndIds")
    resp = strategyService.get_all_strategy_names_and_ids(tenantId)
    return resp

@router.api_route("/dynames/v1/strategy/importSmartSmsStrategyFromExcel", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def importSmartSmsStrategyFromExcelRouter(
    file: UploadFile = File(...)
):
    """
    从 Excel 文件导入智能短信策略数据并创建策略
    
    参数:
    - file: Excel 文件（.xlsx 或 .xls）
    
    Excel 格式要求:
    - 第一行：表头（strategy_name, coupon_id, content_id）
    - 从第二行开始：数据行
    - 必需字段：strategy_name
    - 可选字段：coupon_id, content_id
    """
    logger.info(f"get request:/dynames/v1/strategy/importSmartSmsStrategyFromExcel")
    
    # 读取文件内容
    file_content = await file.read()
    filename = file.filename
    
    # 导入 Excel 数据
    import_result = strategyService.import_smart_sms_strategy_from_excel(file_content, filename)
    
    return import_result

@router.api_route("/dynames/v1/strategy/exportStrategies", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def exportStrategiesRouter(
    request: Request,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
):
    tenantId = request.state.tenantId
    file_stream, filename = strategyService.export_strategies(
        tenantId,
        start_date=start_date,
        end_date=end_date,
        status=status,
    )
    headers = {
        "Content-Disposition": f"attachment; filename*=utf-8''{quote(filename)}"
    }
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )

@router.api_route("/dynames/v1/strategy/downloadImportTemplate", methods=["OPTIONS", "GET"], tags=["Strategy"])
async def downloadImportTemplateRouter(request: Request):
    """下载批量导入策略的Excel模板"""
    file_stream, filename = strategyService.download_import_template()
    headers = {
        "Content-Disposition": f"attachment; filename*=utf-8''{quote(filename)}"
    }
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )

@router.api_route("/dynames/v1/strategy/importStrategies", methods=["OPTIONS", "POST"], tags=["Strategy"])
async def importStrategiesRouter(
    request: Request,
    file: UploadFile = File(...)
):
    tenantId = request.state.tenantId
    userId = request.state.userId
    file_content = await file.read()
    filename = file.filename
    resp = strategyService.import_strategies_from_excel(
        tenant_id=tenantId,
        user_id=userId,
        file_content=file_content,
        filename=filename,
    )
    return resp