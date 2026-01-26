from pydantic import BaseModel
from typing import Optional, List


class SecurityAuditLogView(BaseModel):
    auditId: Optional[int] = None
    eventType: Optional[str] = None
    eventLevel: Optional[str] = None
    userId: Optional[int] = None
    userName: Optional[str] = None
    eventDetail: Optional[str] = None
    ipAddress: Optional[str] = None
    userAgent: Optional[str] = None
    eventTime: Optional[str] = None
    status: Optional[str] = None
    handlerId: Optional[int] = None
    handlerName: Optional[str] = None
    handleTime: Optional[str] = None
    handleRemark: Optional[str] = None
    tenantId: Optional[str] = None

    class Config:
        from_attributes = True


class SecurityAuditLogListView(BaseModel):
    list: List[SecurityAuditLogView]
    total: int
    page: int
    pageSize: int


class SecurityAlertRuleView(BaseModel):
    ruleId: Optional[int] = None
    ruleName: Optional[str] = None
    eventType: Optional[str] = None
    eventLevel: Optional[str] = None
    threshold: Optional[int] = None
    timeWindow: Optional[int] = None
    enabled: Optional[bool] = None
    notificationTypes: Optional[List[str]] = None
    recipients: Optional[List[str]] = None
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    tenantId: Optional[str] = None

    class Config:
        from_attributes = True


class EventTypeOptionView(BaseModel):
    value: str
    label: str

