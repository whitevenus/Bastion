from fastapi import APIRouter, Request, Query, Body
from models.input.security_audit_input import (
    SecurityAuditLogInput, SecurityAuditLogQueryInput,
    SecurityAuditLogUpdateInput, SecurityAlertRuleInput, SecurityAlertRuleUpdateInput
)
from models.response import RespData
from services.security_audit_service import SecurityAuditService
from loguru import logger

router = APIRouter(prefix="/dynames/v1/system/securityAudit", tags=["安全审计"])


@router.get("/list")
async def getSecurityAuditLogListRouter(
    tenantId: str = Query(..., description="租户ID"),
    page: int = Query(1, description="页码"),
    pageSize: int = Query(10, description="每页数量"),
    eventType: str = Query(None, description="事件类型"),
    eventLevel: str = Query(None, description="事件等级"),
    userId: int = Query(None, description="用户ID"),
    startTime: str = Query(None, description="开始时间"),
    endTime: str = Query(None, description="结束时间"),
    status: str = Query(None, description="处理状态")
):
    """获取安全审计日志列表"""
    try:
        query_input = SecurityAuditLogQueryInput(
            tenantId=tenantId,
            page=page,
            pageSize=pageSize,
            eventType=eventType,
            eventLevel=eventLevel,
            userId=userId,
            startTime=startTime,
            endTime=endTime,
            status=status
        )
        service = SecurityAuditService()
        return service.get_security_audit_log_list(query_input)
    except Exception as e:
        logger.error(f"Error in getSecurityAuditLogListRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取安全审计日志列表失败: {str(e)}")


@router.get("/detail")
async def getSecurityAuditLogDetailRouter(
    auditId: int = Query(..., description="审计ID"),
    tenantId: str = Query(..., description="租户ID")
):
    """获取安全审计日志详情"""
    try:
        service = SecurityAuditService()
        return service.get_security_audit_log_detail(auditId, tenantId)
    except Exception as e:
        logger.error(f"Error in getSecurityAuditLogDetailRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取安全审计日志详情失败: {str(e)}")


@router.post("/update")
async def updateSecurityAuditLogRouter(update_input: SecurityAuditLogUpdateInput):
    """更新安全审计日志（处理状态）"""
    try:
        service = SecurityAuditService()
        return service.update_security_audit_log(update_input)
    except Exception as e:
        logger.error(f"Error in updateSecurityAuditLogRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"更新安全审计日志失败: {str(e)}")


@router.get("/eventTypes")
async def getEventTypesRouter(
    tenantId: str = Query(..., description="租户ID")
):
    """获取事件类型列表"""
    try:
        service = SecurityAuditService()
        return service.get_event_types(tenantId)
    except Exception as e:
        logger.error(f"Error in getEventTypesRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取事件类型列表失败: {str(e)}")


@router.post("/record")
async def recordSecurityAuditLogRouter(audit_input: SecurityAuditLogInput):
    """
    记录安全审计日志（内部接口，通常不需要调用）
    
    注意：安全审计日志已由中间件自动记录（如权限拒绝、未授权访问等），
    前端通常不需要手动调用此接口。
    此接口仅用于特殊场景下手动记录安全事件（如前端特定客户端安全事件）。
    """
    try:
        service = SecurityAuditService()
        return service.create_security_audit_log(audit_input)
    except Exception as e:
        logger.error(f"Error in recordSecurityAuditLogRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"记录安全审计日志失败: {str(e)}")


@router.get("/alertRules")
async def getAlertRulesRouter(
    tenantId: str = Query(..., description="租户ID")
):
    """获取安全告警规则列表"""
    try:
        service = SecurityAuditService()
        return service.get_alert_rules(tenantId)
    except Exception as e:
        logger.error(f"Error in getAlertRulesRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"获取安全告警规则列表失败: {str(e)}")


@router.post("/alertRule/create")
async def createAlertRuleRouter(rule_input: SecurityAlertRuleInput):
    """创建安全告警规则"""
    try:
        service = SecurityAuditService()
        return service.create_alert_rule(rule_input)
    except Exception as e:
        logger.error(f"Error in createAlertRuleRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"创建安全告警规则失败: {str(e)}")


@router.post("/alertRule/update")
async def updateAlertRuleRouter(update_input: SecurityAlertRuleUpdateInput):
    """更新安全告警规则"""
    try:
        service = SecurityAuditService()
        return service.update_alert_rule(update_input)
    except Exception as e:
        logger.error(f"Error in updateAlertRuleRouter: {str(e)}")
        return RespData().fail(errorCode="500", errorMessage=f"更新安全告警规则失败: {str(e)}")

