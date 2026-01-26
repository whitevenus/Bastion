from sqlalchemy import Column, BigInteger, String, Boolean, Integer, Text, DateTime, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from models.entity.user_entity import Base


class ChannelRouteEntity(Base):
    __tablename__ = 'channel_route'
    
    RouteId = Column(BigInteger, primary_key=True, name='route_id')
    RouteName = Column(String(100), nullable=False, name='route_name')
    MatchRules = Column(JSONB, nullable=False, name='match_rules')  # JSONB type
    Enabled = Column(Boolean, default=True, name='enabled')
    CreatedAt = Column(DateTime, server_default=func.now(), name='created_at')
    UpdatedAt = Column(DateTime, server_default=func.now(), onupdate=func.now(), name='updated_at')
    CreatedBy = Column(BigInteger, name='created_by')
    TenantId = Column(String(100), nullable=False, name='tenant_id')


class ChannelEntity(Base):
    __tablename__ = 'channel'
    
    ChannelId = Column(BigInteger, primary_key=True, name='channel_id')
    ChannelName = Column(String(100), nullable=False, name='channel_name')
    ChannelUrl = Column(String(500), nullable=False, name='channel_url')
    RouteId = Column(BigInteger, nullable=False, name='route_id')
    Weight = Column(Integer, default=100, name='weight')
    Timeout = Column(Integer, default=5000, name='timeout')
    RetryConfig = Column(JSONB, name='retry_config')  # JSONB type
    HealthStatus = Column(String(20), default='UNKNOWN', name='health_status')
    LastHealthCheck = Column(DateTime, name='last_health_check')
    Enabled = Column(Boolean, default=True, name='enabled')
    CreatedAt = Column(DateTime, server_default=func.now(), name='created_at')
    UpdatedAt = Column(DateTime, server_default=func.now(), onupdate=func.now(), name='updated_at')
    TenantId = Column(String(100), nullable=False, name='tenant_id')

