from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class OperationLogView(BaseModel):
    logId: Optional[int] = None
    userId: Optional[int] = None
    userName: Optional[str] = None
    operationType: Optional[str] = None
    operationObject: Optional[str] = None
    operationAction: Optional[str] = None
    operationDetail: Optional[str] = None
    requestUrl: Optional[str] = None
    requestMethod: Optional[str] = None
    requestParams: Optional[str] = None
    requestBody: Optional[str] = None
    responseCode: Optional[int] = None
    responseData: Optional[str] = None
    ipAddress: Optional[str] = None
    userAgent: Optional[str] = None
    operationTime: Optional[str] = None
    success: Optional[bool] = None
    errorMessage: Optional[str] = None
    beforeData: Optional[str] = None
    afterData: Optional[str] = None
    tenantId: Optional[str] = None

    class Config:
        from_attributes = True


class OperationLogListView(BaseModel):
    list: List[OperationLogView]
    total: int
    page: int
    pageSize: int


class OperationTypeOptionView(BaseModel):
    value: str
    label: str

