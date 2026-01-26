from sqlalchemy import Column, BigInteger, String, Integer, Boolean, Text, DateTime, TIMESTAMP
from sqlalchemy.sql import func
from models.entity.user_entity import Base


class SecurityAuditLogEntity(Base):
    __tablename__ = 'security_audit_log'
    
    AuditId = Column(BigInteger, primary_key=True, name='audit_id')
    EventType = Column(String(50), nullable=False, name='event_type')
    EventLevel = Column(String(20), nullable=False, name='event_level')
    UserId = Column(BigInteger, name='user_id')
    UserName = Column(String(100), name='user_name')
    EventDetail = Column(Text, name='event_detail')
    IpAddress = Column(String(50), name='ip_address')
    UserAgent = Column(Text, name='user_agent')
    EventTime = Column(DateTime, server_default=func.now(), name='event_time')
    Status = Column(String(20), default='PENDING', name='status')
    HandlerId = Column(BigInteger, name='handler_id')
    HandlerName = Column(String(100), name='handler_name')
    HandleTime = Column(DateTime, name='handle_time')
    HandleRemark = Column(Text, name='handle_remark')
    TenantId = Column(String(100), nullable=False, name='tenant_id')


class SecurityAlertRuleEntity(Base):
    __tablename__ = 'security_alert_rule'
    
    RuleId = Column(BigInteger, primary_key=True, name='rule_id')
    RuleName = Column(String(100), nullable=False, name='rule_name')
    EventType = Column(String(50), nullable=False, name='event_type')
    EventLevel = Column(String(20), nullable=False, name='event_level')
    Threshold = Column(Integer, nullable=False, name='threshold')
    TimeWindow = Column(Integer, nullable=False, name='time_window')
    Enabled = Column(Boolean, default=True, name='enabled')
    NotificationTypes = Column(Text, name='notification_types')  # JSONB stored as TEXT
    Recipients = Column(Text, name='recipients')  # JSONB stored as TEXT
    CreatedAt = Column(DateTime, server_default=func.now(), name='created_at')
    UpdatedAt = Column(DateTime, server_default=func.now(), onupdate=func.now(), name='updated_at')
    TenantId = Column(String(100), nullable=False, name='tenant_id')

