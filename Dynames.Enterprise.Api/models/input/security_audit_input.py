from pydantic import BaseModel
from typing import Optional, List


class SecurityAuditLogInput(BaseModel):
    eventType: str
    eventLevel: str
    userId: Optional[int] = None
    userName: Optional[str] = None
    eventDetail: Optional[str] = None
    ipAddress: Optional[str] = None
    userAgent: Optional[str] = None
    tenantId: str


class SecurityAuditLogQueryInput(BaseModel):
    page: Optional[int] = 1
    pageSize: Optional[int] = 10
    eventType: Optional[str] = None
    eventLevel: Optional[str] = None
    userId: Optional[int] = None
    startTime: Optional[str] = None
    endTime: Optional[str] = None
    status: Optional[str] = None
    tenantId: str


class SecurityAuditLogUpdateInput(BaseModel):
    auditId: int
    status: str
    handlerId: Optional[int] = None
    handlerName: Optional[str] = None
    handleRemark: Optional[str] = None
    tenantId: str


class SecurityAlertRuleInput(BaseModel):
    ruleName: str
    eventType: str
    eventLevel: str
    threshold: int
    timeWindow: int
    enabled: Optional[bool] = True
    notificationTypes: Optional[List[str]] = None
    recipients: Optional[List[str]] = None
    tenantId: str


class SecurityAlertRuleUpdateInput(BaseModel):
    ruleId: int
    ruleName: Optional[str] = None
    eventType: Optional[str] = None
    eventLevel: Optional[str] = None
    threshold: Optional[int] = None
    timeWindow: Optional[int] = None
    enabled: Optional[bool] = None
    notificationTypes: Optional[List[str]] = None
    recipients: Optional[List[str]] = None
    tenantId: str

