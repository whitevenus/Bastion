from fastapi import APIRouter, Request, Query
from models.input.operation_log_input import OperationLogInput, OperationLogQueryInput
from models.response import RespData
from services.operation_log_service import OperationLogService
from loguru import logger

router = APIRouter(prefix="/dynames/v1/system/operationLog", tags=["操作日志"])


@router.get("/list")
async def getOperationLogListRouter(
    tenantId: str = Query(..., description="租户ID"),
    page: int = Query(1, description="页码"),
    pageSize: int = Query(10, description="每页数量"),
    operationType: str = Query(None, description="操作类型"),
    operationObject: str = Query(None, description="操作对象"),
    userId: int = Query(None, description="操作人ID"),
    userName: str = Query(None, description="操作人姓名"),
    startTime: str = Query(None, description="开始时间"),
    endTime: str = Query(None, description="结束时间"),
    success: bool = Query(None, description="操作结果")
):
    """获取操作日志列表"""
    try:
        query_input = OperationLogQueryInput(
            tenantId=tenantId,
            page=page,
            pageSize=pageSize,
            operationType=operationType,
            operationObject=operationObject,
            userId=userId,
            userName=userName,
            startTime=startTime,
            endTime=endTime,
            success=success
        )
        service = OperationLogService()
        return service.get_operation_log_list(query_input)
    except Exception as e:
        logger.error(f"Error in getOperationLogListRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取操作日志列表失败: {str(e)}")


@router.get("/detail")
async def getOperationLogDetailRouter(
    logId: int = Query(..., description="日志ID"),
    tenantId: str = Query(..., description="租户ID")
):
    """获取操作日志详情"""
    try:
        service = OperationLogService()
        return service.get_operation_log_detail(logId, tenantId)
    except Exception as e:
        logger.error(f"Error in getOperationLogDetailRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取操作日志详情失败: {str(e)}")


@router.get("/types")
async def getOperationTypesRouter(
    tenantId: str = Query(..., description="租户ID")
):
    """获取操作类型列表"""
    try:
        service = OperationLogService()
        return service.get_operation_types(tenantId)
    except Exception as e:
        logger.error(f"Error in getOperationTypesRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取操作类型列表失败: {str(e)}")


@router.post("/record")
async def recordOperationLogRouter(request: Request, log_input: OperationLogInput):
    """
    记录操作日志（内部接口，通常不需要调用）
    
    注意：操作日志已由中间件自动记录，前端通常不需要手动调用此接口。
    此接口仅用于特殊场景下手动记录日志（如前端特定客户端事件）。
    """
    try:
        service = OperationLogService()
        return service.create_operation_log(log_input)
    except Exception as e:
        logger.error(f"Error in recordOperationLogRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"记录操作日志失败: {str(e)}")

