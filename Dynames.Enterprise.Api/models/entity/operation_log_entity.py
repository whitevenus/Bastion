from sqlalchemy import Column, BigInteger, String, Integer, Boolean, Text, DateTime, TIMESTAMP
from sqlalchemy.sql import func
from models.entity.user_entity import Base


class OperationLogEntity(Base):
    __tablename__ = 'operation_log'
    
    LogId = Column(BigInteger, primary_key=True, name='log_id')
    UserId = Column(BigInteger, nullable=False, name='user_id')
    UserName = Column(String(100), name='user_name')
    OperationType = Column(String(50), nullable=False, name='operation_type')
    OperationObject = Column(String(100), name='operation_object')
    OperationAction = Column(String(50), name='operation_action')
    OperationDetail = Column(String(500), name='operation_detail')
    RequestUrl = Column(String(500), name='request_url')
    RequestMethod = Column(String(10), name='request_method')
    RequestParams = Column(Text, name='request_params')
    RequestBody = Column(Text, name='request_body')
    ResponseCode = Column(Integer, name='response_code')
    ResponseData = Column(Text, name='response_data')
    IpAddress = Column(String(50), name='ip_address')
    UserAgent = Column(Text, name='user_agent')
    OperationTime = Column(DateTime, server_default=func.now(), name='operation_time')
    Success = Column(Boolean, default=True, name='success')
    ErrorMessage = Column(Text, name='error_message')
    BeforeData = Column(Text, name='before_data')
    AfterData = Column(Text, name='after_data')
    TenantId = Column(String(100), nullable=False, name='tenant_id')

