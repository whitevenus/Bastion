from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class RetryConfigInput(BaseModel):
    enabled: Optional[bool] = True
    maxAttempts: Optional[int] = 3
    retryDelay: Optional[int] = 1000
    retryCondition: Optional[List[str]] = None


class ChannelInput(BaseModel):
    channelName: str
    channelUrl: str
    weight: Optional[int] = 100
    timeout: Optional[int] = 5000
    retryConfig: Optional[RetryConfigInput] = None
    enabled: Optional[bool] = True


class MatchRulesInput(BaseModel):
    path: str
    methods: List[str]
    params: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, Any]] = None


class ChannelRouteCreateInput(BaseModel):
    routeName: str
    matchRules: MatchRulesInput
    channels: List[ChannelInput]
    enabled: Optional[bool] = True
    tenantId: str


class ChannelRouteUpdateInput(BaseModel):
    routeId: int
    routeName: Optional[str] = None
    matchRules: Optional[MatchRulesInput] = None
    channels: Optional[List[ChannelInput]] = None
    enabled: Optional[bool] = None
    tenantId: str


class ChannelRouteQueryInput(BaseModel):
    page: Optional[int] = 1
    pageSize: Optional[int] = 10
    enabled: Optional[bool] = None
    tenantId: str


class ChannelRouteTestInput(BaseModel):
    routeId: int
    testUrl: str
    testMethod: str
    testParams: Optional[Dict[str, Any]] = None
    tenantId: str


class ChannelHealthCheckInput(BaseModel):
    channelId: int
    tenantId: str

