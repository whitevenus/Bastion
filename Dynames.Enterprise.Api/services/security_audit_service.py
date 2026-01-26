from datetime import datetime
from typing import Optional, List
import json
from sqlalchemy import and_, or_, func, desc

from lib.db.pg_orm import PostgresORM, postgres_utils
from models.entity.security_audit_entity import SecurityAuditLogEntity, SecurityAlertRuleEntity
from models.input.security_audit_input import (
    SecurityAuditLogInput, SecurityAuditLogQueryInput, 
    SecurityAuditLogUpdateInput, SecurityAlertRuleInput, SecurityAlertRuleUpdateInput
)
from models.view.security_audit_view import (
    SecurityAuditLogView, SecurityAuditLogListView, 
    SecurityAlertRuleView, EventTypeOptionView
)
from models.response import RespData
from loguru import logger
from lib.utils.date_util import DateUtils


class SecurityAuditService:
    def __init__(self):
        self.conn: PostgresORM = postgres_utils

    def create_security_audit_log(self, audit_input: SecurityAuditLogInput) -> RespData:
        """创建安全审计日志"""
        try:
            audit_entity = SecurityAuditLogEntity(
                EventType=audit_input.eventType,
                EventLevel=audit_input.eventLevel,
                UserId=audit_input.userId,
                UserName=audit_input.userName,
                EventDetail=audit_input.eventDetail,
                IpAddress=audit_input.ipAddress,
                UserAgent=audit_input.userAgent,
                TenantId=audit_input.tenantId,
                Status='PENDING',
                EventTime=DateUtils.new_to_yyyy_mm_ddhhmmss()
            )
            self.conn.insert(audit_entity)
            return RespData().success(data={"auditId": audit_entity.AuditId})
        except Exception as e:
            logger.error(f"Error creating security audit log: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"创建安全审计日志失败: {str(e)}")

    def get_security_audit_log_list(self, query_input: SecurityAuditLogQueryInput) -> RespData:
        """获取安全审计日志列表（分页）"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with self.conn.Session() as session:
                    conditions = [SecurityAuditLogEntity.TenantId == query_input.tenantId]
                    
                    if query_input.eventType:
                        conditions.append(SecurityAuditLogEntity.EventType == query_input.eventType)
                    if query_input.eventLevel:
                        conditions.append(SecurityAuditLogEntity.EventLevel == query_input.eventLevel)
                    if query_input.userId:
                        conditions.append(SecurityAuditLogEntity.UserId == query_input.userId)
                    if query_input.status:
                        conditions.append(SecurityAuditLogEntity.Status == query_input.status)
                    if query_input.startTime:
                        conditions.append(SecurityAuditLogEntity.EventTime >= query_input.startTime)
                    if query_input.endTime:
                        conditions.append(SecurityAuditLogEntity.EventTime <= query_input.endTime)

                    total = session.query(func.count(SecurityAuditLogEntity.AuditId)).filter(and_(*conditions)).scalar()

                    page = query_input.page or 1
                    page_size = query_input.pageSize or 10
                    offset = (page - 1) * page_size

                    logs = session.query(SecurityAuditLogEntity).filter(
                        and_(*conditions)
                    ).order_by(desc(SecurityAuditLogEntity.EventTime)).offset(offset).limit(page_size).all()

                    log_list = []
                    for log in logs:
                        log_dict = {
                            "auditId": log.AuditId,
                            "eventType": log.EventType,
                            "eventLevel": log.EventLevel,
                            "userId": log.UserId,
                            "userName": log.UserName,
                            "eventDetail": log.EventDetail,
                            "ipAddress": log.IpAddress,
                            "userAgent": log.UserAgent,
                            "eventTime": log.EventTime.strftime("%Y-%m-%d %H:%M:%S") if log.EventTime else None,
                            "status": log.Status,
                            "handlerId": log.HandlerId,
                            "handlerName": log.HandlerName,
                            "handleTime": log.HandleTime.strftime("%Y-%m-%d %H:%M:%S") if log.HandleTime else None,
                            "handleRemark": log.HandleRemark,
                            "tenantId": log.TenantId
                        }
                        log_list.append(log_dict)

                    result = {
                        "list": log_list,
                        "total": total,
                        "page": page,
                        "pageSize": page_size
                    }
                    return RespData().success(data=result)
            except Exception as e:
                error_str = str(e)
                is_connection_error = (
                    "server closed the connection" in error_str or
                    "OperationalError" in str(type(e).__name__) or
                    "connection" in error_str.lower()
                )
                
                if is_connection_error and attempt < max_retries - 1:
                    logger.warning(f"Database connection error (attempt {attempt + 1}/{max_retries}): {error_str}. Retrying...")
                    import time
                    time.sleep(0.5 * (attempt + 1))  # 递增延迟
                    continue
                else:
                    logger.error(f"Error getting security audit log list: {error_str}")
                    return RespData().fail(errorCode="500", errorMessage=f"获取安全审计日志列表失败: {error_str}")

    def get_security_audit_log_detail(self, audit_id: int, tenant_id: str) -> RespData:
        """获取安全审计日志详情"""
        try:
            with self.conn.Session() as session:
                log = session.query(SecurityAuditLogEntity).filter(
                    and_(
                        SecurityAuditLogEntity.AuditId == audit_id,
                        SecurityAuditLogEntity.TenantId == tenant_id
                    )
                ).first()

                if not log:
                    return RespData().fail(errorCode="404", errorMessage="安全审计日志不存在")

                log_dict = {
                    "auditId": log.AuditId,
                    "eventType": log.EventType,
                    "eventLevel": log.EventLevel,
                    "userId": log.UserId,
                    "userName": log.UserName,
                    "eventDetail": log.EventDetail,
                    "ipAddress": log.IpAddress,
                    "userAgent": log.UserAgent,
                    "eventTime": log.EventTime.strftime("%Y-%m-%d %H:%M:%S") if log.EventTime else None,
                    "status": log.Status,
                    "handlerId": log.HandlerId,
                    "handlerName": log.HandlerName,
                    "handleTime": log.HandleTime.strftime("%Y-%m-%d %H:%M:%S") if log.HandleTime else None,
                    "handleRemark": log.HandleRemark,
                    "tenantId": log.TenantId
                }
                return RespData().success(data=log_dict)
        except Exception as e:
            logger.error(f"Error getting security audit log detail: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取安全审计日志详情失败: {str(e)}")

    def update_security_audit_log(self, update_input: SecurityAuditLogUpdateInput) -> RespData:
        """更新安全审计日志（处理状态）"""
        try:
            with self.conn.Session() as session:
                log = session.query(SecurityAuditLogEntity).filter(
                    and_(
                        SecurityAuditLogEntity.AuditId == update_input.auditId,
                        SecurityAuditLogEntity.TenantId == update_input.tenantId
                    )
                ).first()

                if not log:
                    return RespData().fail(errorCode="404", errorMessage="安全审计日志不存在")

                log.Status = update_input.status
                if update_input.handlerId:
                    log.HandlerId = update_input.handlerId
                if update_input.handlerName:
                    log.HandlerName = update_input.handlerName
                if update_input.handleRemark:
                    log.HandleRemark = update_input.handleRemark
                log.HandleTime = DateUtils.new_to_yyyy_mm_ddhhmmss()

                self.conn.update(log)
                return RespData().success(data={"auditId": log.AuditId})
        except Exception as e:
            logger.error(f"Error updating security audit log: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"更新安全审计日志失败: {str(e)}")

    def get_event_types(self, tenant_id: str) -> RespData:
        """获取事件类型列表"""
        try:
            types = [
                {"value": "LOGIN_FAILED", "label": "登录失败"},
                {"value": "PERMISSION_DENIED", "label": "权限拒绝"},
                {"value": "SENSITIVE_OPERATION", "label": "敏感操作"},
                {"value": "DATA_ABNORMAL_ACCESS", "label": "数据异常访问"},
                {"value": "API_ABNORMAL_CALL", "label": "API异常调用"},
                {"value": "ACCOUNT_LOCKED", "label": "账户锁定"},
                {"value": "ACCOUNT_UNLOCKED", "label": "账户解锁"}
            ]
            return RespData().success(data=types)
        except Exception as e:
            logger.error(f"Error getting event types: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取事件类型列表失败: {str(e)}")

    def create_alert_rule(self, rule_input: SecurityAlertRuleInput) -> RespData:
        """创建安全告警规则"""
        try:
            rule_entity = SecurityAlertRuleEntity(
                RuleName=rule_input.ruleName,
                EventType=rule_input.eventType,
                EventLevel=rule_input.eventLevel,
                Threshold=rule_input.threshold,
                TimeWindow=rule_input.timeWindow,
                Enabled=rule_input.enabled,
                NotificationTypes=json.dumps(rule_input.notificationTypes) if rule_input.notificationTypes else None,
                Recipients=json.dumps(rule_input.recipients) if rule_input.recipients else None,
                TenantId=rule_input.tenantId
            )
            self.conn.insert(rule_entity)
            return RespData().success(data={"ruleId": rule_entity.RuleId})
        except Exception as e:
            logger.error(f"Error creating alert rule: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"创建安全告警规则失败: {str(e)}")

    def get_alert_rules(self, tenant_id: str) -> RespData:
        """获取安全告警规则列表"""
        try:
            with self.conn.Session() as session:
                rules = session.query(SecurityAlertRuleEntity).filter(
                    SecurityAlertRuleEntity.TenantId == tenant_id
                ).all()

                rule_list = []
                for rule in rules:
                    rule_dict = {
                        "ruleId": rule.RuleId,
                        "ruleName": rule.RuleName,
                        "eventType": rule.EventType,
                        "eventLevel": rule.EventLevel,
                        "threshold": rule.Threshold,
                        "timeWindow": rule.TimeWindow,
                        "enabled": rule.Enabled,
                        "notificationTypes": json.loads(rule.NotificationTypes) if rule.NotificationTypes else [],
                        "recipients": json.loads(rule.Recipients) if rule.Recipients else [],
                        "createdAt": rule.CreatedAt.strftime("%Y-%m-%d %H:%M:%S") if rule.CreatedAt else None,
                        "updatedAt": rule.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S") if rule.UpdatedAt else None,
                        "tenantId": rule.TenantId
                    }
                    rule_list.append(rule_dict)

                return RespData().success(data=rule_list)
        except Exception as e:
            logger.error(f"Error getting alert rules: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取安全告警规则列表失败: {str(e)}")

    def update_alert_rule(self, update_input: SecurityAlertRuleUpdateInput) -> RespData:
        """更新安全告警规则"""
        try:
            with self.conn.Session() as session:
                rule = session.query(SecurityAlertRuleEntity).filter(
                    and_(
                        SecurityAlertRuleEntity.RuleId == update_input.ruleId,
                        SecurityAlertRuleEntity.TenantId == update_input.tenantId
                    )
                ).first()

                if not rule:
                    return RespData().fail(errorCode="404", errorMessage="安全告警规则不存在")

                if update_input.ruleName:
                    rule.RuleName = update_input.ruleName
                if update_input.eventType:
                    rule.EventType = update_input.eventType
                if update_input.eventLevel:
                    rule.EventLevel = update_input.eventLevel
                if update_input.threshold is not None:
                    rule.Threshold = update_input.threshold
                if update_input.timeWindow is not None:
                    rule.TimeWindow = update_input.timeWindow
                if update_input.enabled is not None:
                    rule.Enabled = update_input.enabled
                if update_input.notificationTypes is not None:
                    rule.NotificationTypes = json.dumps(update_input.notificationTypes)
                if update_input.recipients is not None:
                    rule.Recipients = json.dumps(update_input.recipients)
                rule.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()

                self.conn.update(rule)
                return RespData().success(data={"ruleId": rule.RuleId})
        except Exception as e:
            logger.error(f"Error updating alert rule: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"更新安全告警规则失败: {str(e)}")

