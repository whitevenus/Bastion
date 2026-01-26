# -*- coding: utf-8 -*-
from sqlalchemy import Column, BigInteger, String, Date, DECIMAL, DateTime, Index
from lib.db.pg_orm import Base


class ConversionEffectKpiEntity(Base):
    """转化效果KPI汇总数据表"""
    __tablename__ = 'conversionEffectKpi'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    stat_date = Column(Date, nullable=False, comment='统计日期')
    channel = Column(String(50), nullable=True, comment='渠道: sms, app_push, wechat, wecom, email, NULL表示全部')
    sent_users = Column(BigInteger, default=0, comment='发送用户数')
    converted_users = Column(BigInteger, default=0, comment='转化用户数')
    user_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='用户转化率 (%)')
    order_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='订单转化率 (%)')
    avg_order_value = Column(DECIMAL(12, 2), default=0, comment='平均订单价值')
    roi = Column(DECIMAL(10, 4), default=0, comment='ROI')
    sms_roi = Column(DECIMAL(10, 4), default=0, comment='短信ROI')
    group_type = Column(String(20), default='normal', comment='组类型: normal=正常组, control=控制组')
    control_group_users = Column(BigInteger, default=0, comment='控制组用户数')
    control_group_converted_users = Column(BigInteger, default=0, comment='控制组转化用户数')
    control_group_user_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='控制组用户转化率 (%)')
    control_group_order_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='控制组订单转化率 (%)')
    control_group_avg_order_value = Column(DECIMAL(12, 2), default=0, comment='控制组平均订单价值')
    control_group_roi = Column(DECIMAL(10, 4), default=0, comment='控制组ROI')
    lift_rate = Column(DECIMAL(10, 4), default=0, comment='提升率 (%)')
    created_at = Column(DateTime, nullable=True, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, comment='更新时间')
    
    __table_args__ = (
        Index('idxKpiDate', 'stat_date'),
        Index('idxKpiChannel', 'channel'),
        Index('idxKpiGroupType', 'group_type'),
        Index('idxKpiDateChannelGroup', 'stat_date', 'channel', 'group_type'),
        {'comment': '转化效果KPI汇总数据表'}
    )

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ConversionEffectDetailEntity(Base):
    """转化效果策略详情数据表"""
    __tablename__ = 'conversionEffectDetail'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    strategy_id = Column(String(100), nullable=False, comment='策略ID')
    strategy_name = Column(String(255), nullable=False, comment='策略名称')
    channel = Column(String(50), nullable=False, comment='渠道: sms, app_push, wechat, wecom, email')
    stat_date = Column(Date, nullable=False, comment='统计日期')
    sent_users = Column(BigInteger, default=0, comment='发送用户数')
    converted_users = Column(BigInteger, default=0, comment='转化用户数')
    user_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='用户转化率 (%)')
    order_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='订单转化率 (%)')
    avg_order_value = Column(DECIMAL(12, 2), default=0, comment='平均订单价值')
    roi = Column(DECIMAL(10, 4), default=0, comment='ROI')
    sms_roi = Column(DECIMAL(10, 4), default=0, comment='短信ROI')
    last_7days_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='最近7天转化率 (%)')
    group_type = Column(String(20), default='normal', comment='组类型: normal=正常组, control=控制组')
    control_group_users = Column(BigInteger, default=0, comment='控制组用户数')
    control_group_converted_users = Column(BigInteger, default=0, comment='控制组转化用户数')
    control_group_user_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='控制组用户转化率 (%)')
    control_group_order_conversion_rate = Column(DECIMAL(10, 4), default=0, comment='控制组订单转化率 (%)')
    control_group_avg_order_value = Column(DECIMAL(12, 2), default=0, comment='控制组平均订单价值')
    control_group_roi = Column(DECIMAL(10, 4), default=0, comment='控制组ROI')
    lift_rate = Column(DECIMAL(10, 4), default=0, comment='提升率 (%)')
    created_at = Column(DateTime, nullable=True, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, comment='更新时间')
    
    __table_args__ = (
        Index('idxDetailStrategy', 'strategy_id'),
        Index('idxDetailDate', 'stat_date'),
        Index('idxDetailChannel', 'channel'),
        Index('idxDetailName', 'strategy_name'),
        Index('idxDetailGroupType', 'group_type'),
        Index('idxDetailStrategyGroup', 'strategy_id', 'group_type'),
        Index('idxDetailDateChannelGroup', 'stat_date', 'channel', 'group_type'),
        {'comment': '转化效果策略详情数据表'}
    )

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

