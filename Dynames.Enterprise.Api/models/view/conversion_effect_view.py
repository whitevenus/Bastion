# -*- coding: utf-8 -*-
from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal


class ConversionKpiDataView(BaseModel):
    """KPI数据视图"""
    sentUsers: int = 0
    sentUsersChange: float = 0.0
    convertedUsers: int = 0
    convertedUsersChange: float = 0.0
    userConversionRate: float = 0.0
    userConversionRateChange: float = 0.0
    orderConversionRate: float = 0.0
    orderConversionRateChange: float = 0.0
    avgOrderValue: float = 0.0
    avgOrderValueChange: float = 0.0
    roi: float = 0.0
    roiChange: float = 0.0
    smsRoi: float = 0.0
    smsRoiChange: float = 0.0
    # 控制组相关字段（可选）
    controlGroupUsers: Optional[int] = None
    controlGroupConvertedUsers: Optional[int] = None
    controlGroupUserConversionRate: Optional[float] = None
    controlGroupOrderConversionRate: Optional[float] = None
    controlGroupAvgOrderValue: Optional[float] = None
    controlGroupRoi: Optional[float] = None
    liftRate: Optional[float] = None


class StrategyDetailView(BaseModel):
    """策略详情视图"""
    id: Optional[int] = None
    strategyName: str
    channel: str
    sentUsers: int = 0
    convertedUsers: int = 0
    userConversionRate: float = 0.0
    orderConversionRate: float = 0.0
    avgOrderValue: float = 0.0
    roi: float = 0.0
    smsRoi: float = 0.0
    last7DaysConversionRate: float = 0.0
    # 控制组相关字段（可选）
    controlGroupUserConversionRate: Optional[float] = None
    liftRate: Optional[float] = None


class ConversionTableDataView(BaseModel):
    """表格数据视图"""
    list: List[StrategyDetailView]
    total: int


class ChannelOptionView(BaseModel):
    """渠道选项视图"""
    label: str
    value: str

