from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class RetryConfigView(BaseModel):
    enabled: Optional[bool] = True
    maxAttempts: Optional[int] = 3
    retryDelay: Optional[int] = 1000
    retryCondition: Optional[List[str]] = None


class ChannelView(BaseModel):
    channelId: Optional[int] = None
    channelName: Optional[str] = None
    channelUrl: Optional[str] = None
    routeId: Optional[int] = None
    weight: Optional[int] = 100
    timeout: Optional[int] = 5000
    retryConfig: Optional[RetryConfigView] = None
    healthStatus: Optional[str] = 'UNKNOWN'
    lastHealthCheck: Optional[str] = None
    enabled: Optional[bool] = True
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    tenantId: Optional[str] = None

    class Config:
        from_attributes = True


class MatchRulesView(BaseModel):
    path: Optional[str] = None
    methods: Optional[List[str]] = None
    params: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, Any]] = None


class ChannelRouteView(BaseModel):
    routeId: Optional[int] = None
    routeName: Optional[str] = None
    matchRules: Optional[MatchRulesView] = None
    enabled: Optional[bool] = True
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    createdBy: Optional[int] = None
    tenantId: Optional[str] = None
    channels: Optional[List[ChannelView]] = None

    class Config:
        from_attributes = True


class ChannelRouteListView(BaseModel):
    list: List[ChannelRouteView]
    total: int
    page: int
    pageSize: int


class ChannelRouteTestView(BaseModel):
    success: bool
    channelUsed: Optional[str] = None
    responseTime: Optional[int] = None
    responseCode: Optional[int] = None
    errorMessage: Optional[str] = None

