from datetime import datetime
from typing import Optional, List, Dict, Any
import json
import requests
from sqlalchemy import and_, or_, func, desc

from lib.db.pg_orm import PostgresORM, postgres_utils
from models.entity.channel_route_entity import ChannelRouteEntity, ChannelEntity
from models.input.channel_route_input import (
    ChannelRouteCreateInput, ChannelRouteUpdateInput, 
    ChannelRouteQueryInput, ChannelRouteTestInput, ChannelHealthCheckInput
)
from models.view.channel_route_view import (
    ChannelRouteView, ChannelRouteListView, ChannelView, 
    MatchRulesView, RetryConfigView, ChannelRouteTestView
)
from models.response import RespData
from loguru import logger
from lib.utils.date_util import DateUtils


class ChannelRouteService:
    def __init__(self):
        self.conn: PostgresORM = postgres_utils

    def create_channel_route(self, route_input: ChannelRouteCreateInput) -> RespData:
        """创建渠道路由"""
        try:
            with self.conn.Session() as session:
                # 创建路由
                # MatchRules 是 JSONB 类型，直接存储字典
                match_rules_dict = route_input.matchRules.dict() if route_input.matchRules else {}
                route_entity = ChannelRouteEntity(
                    RouteName=route_input.routeName,
                    MatchRules=match_rules_dict,  # JSONB 类型直接存储字典
                    Enabled=route_input.enabled,
                    TenantId=route_input.tenantId
                )
                session.add(route_entity)
                session.flush()  # 获取route_id

                # 创建渠道
                for channel_input in route_input.channels:
                    # RetryConfig 是 JSONB 类型，直接存储字典
                    retry_config_dict = channel_input.retryConfig.dict() if channel_input.retryConfig else None
                    channel_entity = ChannelEntity(
                        ChannelName=channel_input.channelName,
                        ChannelUrl=channel_input.channelUrl,
                        RouteId=route_entity.RouteId,
                        Weight=channel_input.weight,
                        Timeout=channel_input.timeout,
                        RetryConfig=retry_config_dict,  # JSONB 类型直接存储字典
                        Enabled=channel_input.enabled,
                        TenantId=route_input.tenantId
                    )
                    session.add(channel_entity)

                session.commit()
                return RespData().success(data={"routeId": route_entity.RouteId})
        except Exception as e:
            logger.error(f"Error creating channel route: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"创建渠道路由失败: {str(e)}")

    def get_channel_route_list(self, query_input: ChannelRouteQueryInput) -> RespData:
        """获取渠道路由列表（分页）"""
        try:
            with self.conn.Session() as session:
                conditions = [ChannelRouteEntity.TenantId == query_input.tenantId]
                
                if query_input.enabled is not None:
                    conditions.append(ChannelRouteEntity.Enabled == query_input.enabled)

                total = session.query(func.count(ChannelRouteEntity.RouteId)).filter(and_(*conditions)).scalar()

                page = query_input.page or 1
                page_size = query_input.pageSize or 10
                offset = (page - 1) * page_size

                routes = session.query(ChannelRouteEntity).filter(
                    and_(*conditions)
                ).order_by(desc(ChannelRouteEntity.CreatedAt)).offset(offset).limit(page_size).all()

                route_list = []
                for route in routes:
                    # 获取关联的渠道
                    channels = session.query(ChannelEntity).filter(
                        ChannelEntity.RouteId == route.RouteId
                    ).all()

                    channel_list = []
                    for channel in channels:
                        retry_config = None
                        if channel.RetryConfig:
                            try:
                                # RetryConfig 是 JSONB 类型，可能是 dict 或 str
                                if isinstance(channel.RetryConfig, dict):
                                    retry_config = RetryConfigView(**channel.RetryConfig)
                                elif isinstance(channel.RetryConfig, str):
                                    retry_config = RetryConfigView(**json.loads(channel.RetryConfig))
                                else:
                                    retry_config = RetryConfigView(**channel.RetryConfig)
                            except Exception as e:
                                logger.warning(f"解析 RetryConfig 失败: {e}, 原始值: {channel.RetryConfig}")
                                pass

                        # 构建重试配置字典，确保所有字段都有值
                        retry_config_dict = None
                        if retry_config:
                            retry_config_dict = {
                                "enabled": retry_config.enabled if retry_config.enabled is not None else True,
                                "maxAttempts": retry_config.maxAttempts if retry_config.maxAttempts is not None else 3,
                                "retryDelay": retry_config.retryDelay if retry_config.retryDelay is not None else 1000,
                                "retryCondition": retry_config.retryCondition if retry_config.retryCondition else []
                            }

                        channel_dict = {
                            "channelId": channel.ChannelId,
                            "channelName": channel.ChannelName or "",  # 确保不为 None
                            "channelUrl": channel.ChannelUrl or "",
                            "routeId": channel.RouteId,
                            "weight": channel.Weight or 100,
                            "timeout": channel.Timeout or 5000,
                            "retryConfig": retry_config_dict,
                            "healthStatus": channel.HealthStatus or "UNKNOWN",
                            "lastHealthCheck": channel.LastHealthCheck.strftime("%Y-%m-%d %H:%M:%S") if channel.LastHealthCheck else None,
                            "enabled": channel.Enabled if channel.Enabled is not None else True,
                            "createdAt": channel.CreatedAt.strftime("%Y-%m-%d %H:%M:%S") if channel.CreatedAt else None,
                            "updatedAt": channel.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S") if channel.UpdatedAt else None,
                            "tenantId": channel.TenantId
                        }
                        channel_list.append(channel_dict)

                    match_rules = None
                    if route.MatchRules:
                        try:
                            # MatchRules 是 JSONB 类型，可能是 dict 或 str
                            if isinstance(route.MatchRules, dict):
                                match_rules = MatchRulesView(**route.MatchRules)
                            elif isinstance(route.MatchRules, str):
                                match_rules = MatchRulesView(**json.loads(route.MatchRules))
                            else:
                                match_rules = MatchRulesView(**route.MatchRules)
                        except Exception as e:
                            logger.warning(f"解析 MatchRules 失败: {e}, 原始值: {route.MatchRules}")
                            pass

                    # 构建匹配规则字典，确保所有字段都有值
                    match_rules_dict = None
                    if match_rules:
                        match_rules_dict = {
                            "path": match_rules.path or "",
                            "methods": match_rules.methods or [],
                            "params": match_rules.params or {},
                            "headers": match_rules.headers or {}
                        }
                    
                    route_dict = {
                        "routeId": route.RouteId,
                        "routeName": route.RouteName or "",  # 确保不为 None
                        "matchRules": match_rules_dict,
                        "enabled": route.Enabled if route.Enabled is not None else True,
                        "createdAt": route.CreatedAt.strftime("%Y-%m-%d %H:%M:%S") if route.CreatedAt else None,
                        "updatedAt": route.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S") if route.UpdatedAt else None,
                        "createdBy": route.CreatedBy,
                        "tenantId": route.TenantId,
                        "channels": channel_list
                    }
                    route_list.append(route_dict)

                result = {
                    "list": route_list,
                    "total": total,
                    "page": page,
                    "pageSize": page_size
                }
                return RespData().success(data=result)
        except Exception as e:
            logger.error(f"Error getting channel route list: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取渠道路由列表失败: {str(e)}")

    def update_channel_route(self, update_input: ChannelRouteUpdateInput) -> RespData:
        """更新渠道路由"""
        try:
            with self.conn.Session() as session:
                route = session.query(ChannelRouteEntity).filter(
                    and_(
                        ChannelRouteEntity.RouteId == update_input.routeId,
                        ChannelRouteEntity.TenantId == update_input.tenantId
                    )
                ).first()

                if not route:
                    return RespData().fail(errorCode="404", errorMessage="渠道路由不存在")

                if update_input.routeName:
                    route.RouteName = update_input.routeName
                if update_input.matchRules:
                    # MatchRules 是 JSONB 类型，直接存储字典
                    route.MatchRules = update_input.matchRules.dict()
                if update_input.enabled is not None:
                    route.Enabled = update_input.enabled
                route.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()

                # 更新渠道
                if update_input.channels:
                    # 删除旧渠道
                    session.query(ChannelEntity).filter(
                        ChannelEntity.RouteId == route.RouteId
                    ).delete()

                    # 创建新渠道
                    for channel_input in update_input.channels:
                        # RetryConfig 是 JSONB 类型，直接存储字典
                        retry_config_dict = channel_input.retryConfig.dict() if channel_input.retryConfig else None
                        channel_entity = ChannelEntity(
                            ChannelName=channel_input.channelName,
                            ChannelUrl=channel_input.channelUrl,
                            RouteId=route.RouteId,
                            Weight=channel_input.weight,
                            Timeout=channel_input.timeout,
                            RetryConfig=retry_config_dict,  # JSONB 类型直接存储字典
                            Enabled=channel_input.enabled,
                            TenantId=update_input.tenantId
                        )
                        session.add(channel_entity)

                session.commit()
                return RespData().success(data={"routeId": route.RouteId})
        except Exception as e:
            logger.error(f"Error updating channel route: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"更新渠道路由失败: {str(e)}")

    def delete_channel_route(self, route_id: int, tenant_id: str) -> RespData:
        """删除渠道路由"""
        try:
            with self.conn.Session() as session:
                route = session.query(ChannelRouteEntity).filter(
                    and_(
                        ChannelRouteEntity.RouteId == route_id,
                        ChannelRouteEntity.TenantId == tenant_id
                    )
                ).first()

                if not route:
                    return RespData().fail(errorCode="404", errorMessage="渠道路由不存在")

                # 删除关联的渠道（级联删除）
                session.query(ChannelEntity).filter(
                    ChannelEntity.RouteId == route_id
                ).delete()

                # 删除路由
                session.delete(route)
                session.commit()
                return RespData().success(data={"routeId": route_id})
        except Exception as e:
            logger.error(f"Error deleting channel route: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"删除渠道路由失败: {str(e)}")

    def test_channel_route(self, test_input: ChannelRouteTestInput) -> RespData:
        """测试渠道路由"""
        try:
            with self.conn.Session() as session:
                route = session.query(ChannelRouteEntity).filter(
                    and_(
                        ChannelRouteEntity.RouteId == test_input.routeId,
                        ChannelRouteEntity.TenantId == test_input.tenantId,
                        ChannelRouteEntity.Enabled == True
                    )
                ).first()

                if not route:
                    return RespData().fail(errorCode="404", errorMessage="渠道路由不存在或未启用")

                # 获取启用的渠道
                channels = session.query(ChannelEntity).filter(
                    and_(
                        ChannelEntity.RouteId == route.RouteId,
                        ChannelEntity.Enabled == True
                    )
                ).order_by(desc(ChannelEntity.Weight)).all()

                if not channels:
                    return RespData().fail(errorCode="404", errorMessage="没有可用的渠道")

                # 选择权重最高的渠道进行测试
                channel = channels[0]
                test_url = f"{channel.ChannelUrl.rstrip('/')}/{test_input.testUrl.lstrip('/')}"

                import time
                start_time = time.time()
                try:
                    response = requests.request(
                        method=test_input.testMethod,
                        url=test_url,
                        params=test_input.testParams,
                        timeout=channel.Timeout / 1000.0 if channel.Timeout else 5
                    )
                    response_time = int((time.time() - start_time) * 1000)

                    result = {
                        "success": response.status_code < 400,
                        "channelUsed": channel.ChannelName,
                        "responseTime": response_time,
                        "responseCode": response.status_code,
                        "errorMessage": None if response.status_code < 400 else f"HTTP {response.status_code}"
                    }
                except Exception as e:
                    result = {
                        "success": False,
                        "channelUsed": channel.ChannelName,
                        "responseTime": None,
                        "responseCode": None,
                        "errorMessage": str(e)
                    }

                return RespData().success(data=result)
        except Exception as e:
            logger.error(f"Error testing channel route: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"测试渠道路由失败: {str(e)}")

    def check_channel_health(self, health_input: ChannelHealthCheckInput) -> RespData:
        """检查渠道健康状态"""
        try:
            with self.conn.Session() as session:
                channel = session.query(ChannelEntity).filter(
                    and_(
                        ChannelEntity.ChannelId == health_input.channelId,
                        ChannelEntity.TenantId == health_input.tenantId
                    )
                ).first()

                if not channel:
                    return RespData().fail(errorCode="404", errorMessage="渠道不存在")

                import time
                start_time = time.time()
                try:
                    # 发送HEAD请求进行健康检查
                    response = requests.head(
                        channel.ChannelUrl,
                        timeout=channel.Timeout / 1000.0 if channel.Timeout else 5
                    )
                    response_time = int((time.time() - start_time) * 1000)

                    # 更新健康状态
                    if response.status_code < 400:
                        channel.HealthStatus = 'HEALTHY'
                    else:
                        channel.HealthStatus = 'UNHEALTHY'
                    channel.LastHealthCheck = DateUtils.new_to_yyyy_mm_ddhhmmss()

                    session.commit()

                    result = {
                        "healthStatus": channel.HealthStatus,
                        "lastHealthCheck": channel.LastHealthCheck.strftime("%Y-%m-%d %H:%M:%S"),
                        "responseTime": response_time,
                        "responseCode": response.status_code
                    }
                except Exception as e:
                    channel.HealthStatus = 'UNHEALTHY'
                    channel.LastHealthCheck = DateUtils.new_to_yyyy_mm_ddhhmmss()
                    session.commit()

                    result = {
                        "healthStatus": 'UNHEALTHY',
                        "lastHealthCheck": channel.LastHealthCheck.strftime("%Y-%m-%d %H:%M:%S"),
                        "responseTime": None,
                        "responseCode": None,
                        "errorMessage": str(e)
                    }

                return RespData().success(data=result)
        except Exception as e:
            logger.error(f"Error checking channel health: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"检查渠道健康状态失败: {str(e)}")

