from pydantic import BaseModel
from typing import Optional


class OperationLogInput(BaseModel):
    userId: Optional[int] = None
    userName: Optional[str] = None
    operationType: str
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
    success: Optional[bool] = True
    errorMessage: Optional[str] = None
    beforeData: Optional[str] = None
    afterData: Optional[str] = None
    tenantId: str


class OperationLogQueryInput(BaseModel):
    page: Optional[int] = 1
    pageSize: Optional[int] = 10
    operationType: Optional[str] = None
    operationObject: Optional[str] = None
    userId: Optional[int] = None
    userName: Optional[str] = None
    startTime: Optional[str] = None
    endTime: Optional[str] = None
    success: Optional[bool] = None
    tenantId: str

