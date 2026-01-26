from datetime import datetime
from typing import Optional, List
import json
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.orm import Session

from lib.db.pg_orm import PostgresORM, postgres_utils
from models.entity.operation_log_entity import OperationLogEntity
from models.input.operation_log_input import OperationLogInput, OperationLogQueryInput
from models.view.operation_log_view import OperationLogView, OperationLogListView, OperationTypeOptionView
from models.response import RespData
from loguru import logger
from lib.utils.date_util import DateUtils


class OperationLogService:
    def __init__(self):
        self.conn: PostgresORM = postgres_utils

    def create_operation_log(self, log_input: OperationLogInput) -> RespData:
        """创建操作日志"""
        try:
            log_entity = OperationLogEntity(
                UserId=log_input.userId,
                UserName=log_input.userName,
                OperationType=log_input.operationType,
                OperationObject=log_input.operationObject,
                OperationAction=log_input.operationAction,
                OperationDetail=log_input.operationDetail,
                RequestUrl=log_input.requestUrl,
                RequestMethod=log_input.requestMethod,
                RequestParams=log_input.requestParams,
                RequestBody=log_input.requestBody,
                ResponseCode=log_input.responseCode,
                ResponseData=log_input.responseData,
                IpAddress=log_input.ipAddress,
                UserAgent=log_input.userAgent,
                Success=log_input.success,
                ErrorMessage=log_input.errorMessage,
                BeforeData=log_input.beforeData,
                AfterData=log_input.afterData,
                TenantId=log_input.tenantId,
                OperationTime=DateUtils.new_to_yyyy_mm_ddhhmmss()
            )
            self.conn.insert(log_entity)
            return RespData().success(data={"logId": log_entity.LogId})
        except Exception as e:
            logger.error(f"Error creating operation log: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"创建操作日志失败: {str(e)}")

    def get_operation_log_list(self, query_input: OperationLogQueryInput) -> RespData:
        """获取操作日志列表（分页）"""
        try:
            with self.conn.Session() as session:
                # 构建查询条件
                conditions = [OperationLogEntity.TenantId == query_input.tenantId]
                
                if query_input.operationType:
                    conditions.append(OperationLogEntity.OperationType == query_input.operationType)
                if query_input.operationObject:
                    conditions.append(OperationLogEntity.OperationObject == query_input.operationObject)
                if query_input.userId:
                    conditions.append(OperationLogEntity.UserId == query_input.userId)
                if query_input.userName:
                    conditions.append(OperationLogEntity.UserName.like(f"%{query_input.userName}%"))
                if query_input.success is not None:
                    conditions.append(OperationLogEntity.Success == query_input.success)
                if query_input.startTime:
                    conditions.append(OperationLogEntity.OperationTime >= query_input.startTime)
                if query_input.endTime:
                    conditions.append(OperationLogEntity.OperationTime <= query_input.endTime)

                # 获取总数
                total = session.query(func.count(OperationLogEntity.LogId)).filter(and_(*conditions)).scalar()

                # 分页查询
                page = query_input.page or 1
                page_size = query_input.pageSize or 10
                offset = (page - 1) * page_size

                logs = session.query(OperationLogEntity).filter(
                    and_(*conditions)
                ).order_by(desc(OperationLogEntity.LogId)).offset(offset).limit(page_size).all()

                # 转换为视图模型
                log_list = []
                for log in logs:
                    log_dict = {
                        "logId": log.LogId,
                        "userId": log.UserId,
                        "userName": log.UserName,
                        "operationType": log.OperationType,
                        "operationObject": log.OperationObject,
                        "operationAction": log.OperationAction,
                        "operationDetail": log.OperationDetail,
                        "requestUrl": log.RequestUrl,
                        "requestMethod": log.RequestMethod,
                        "requestParams": log.RequestParams,
                        "requestBody": log.RequestBody,
                        "responseCode": log.ResponseCode,
                        "responseData": log.ResponseData,
                        "ipAddress": log.IpAddress,
                        "userAgent": log.UserAgent,
                        "operationTime": log.OperationTime.strftime("%Y-%m-%d %H:%M:%S") if log.OperationTime else None,
                        "success": log.Success,
                        "errorMessage": log.ErrorMessage,
                        "beforeData": log.BeforeData,
                        "afterData": log.AfterData,
                        "tenantId": log.TenantId
                    }
                    log_list.append(log_dict)

                result = {
                    "list": log_list,
                    "total": total,
                    "page": page,
                    "pageSize": page_size
                }
                return RespData().success(data=result)
        except Exception as e:
            logger.error(f"Error getting operation log list: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取操作日志列表失败: {str(e)}")

    def get_operation_log_detail(self, log_id: int, tenant_id: str) -> RespData:
        """获取操作日志详情"""
        try:
            with self.conn.Session() as session:
                log = session.query(OperationLogEntity).filter(
                    and_(
                        OperationLogEntity.LogId == log_id,
                        OperationLogEntity.TenantId == tenant_id
                    )
                ).first()

                if not log:
                    return RespData().fail(errorCode="404", errorMessage="操作日志不存在")

                log_dict = {
                    "logId": log.LogId,
                    "userId": log.UserId,
                    "userName": log.UserName,
                    "operationType": log.OperationType,
                    "operationObject": log.OperationObject,
                    "operationAction": log.OperationAction,
                    "operationDetail": log.OperationDetail,
                    "requestUrl": log.RequestUrl,
                    "requestMethod": log.RequestMethod,
                    "requestParams": log.RequestParams,
                    "requestBody": log.RequestBody,
                    "responseCode": log.ResponseCode,
                    "responseData": log.ResponseData,
                    "ipAddress": log.IpAddress,
                    "userAgent": log.UserAgent,
                    "operationTime": log.OperationTime.strftime("%Y-%m-%d %H:%M:%S") if log.OperationTime else None,
                    "success": log.Success,
                    "errorMessage": log.ErrorMessage,
                    "beforeData": log.BeforeData,
                    "afterData": log.AfterData,
                    "tenantId": log.TenantId
                }
                return RespData().success(data=log_dict)
        except Exception as e:
            logger.error(f"Error getting operation log detail: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取操作日志详情失败: {str(e)}")

    def get_operation_types(self, tenant_id: str) -> RespData:
        """获取操作类型列表"""
        try:
            types = [
                {"value": "CREATE", "label": "新增"},
                {"value": "UPDATE", "label": "更新"},
                {"value": "DELETE", "label": "删除"},
                {"value": "QUERY", "label": "查询"},
                {"value": "LOGIN", "label": "登录"},
                {"value": "LOGOUT", "label": "登出"},
                {"value": "EXPORT", "label": "导出"},
                {"value": "IMPORT", "label": "导入"}
            ]
            return RespData().success(data=types)
        except Exception as e:
            logger.error(f"Error getting operation types: {str(e)}")
            return RespData().fail(errorCode="500", errorMessage=f"获取操作类型列表失败: {str(e)}")

