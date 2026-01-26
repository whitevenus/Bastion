from fastapi import APIRouter, Response, Request
from fastapi.responses import JSONResponse
from loguru import logger
from lib.constants import TenantStatus
from services.authority_service import authorityService, token_util
from models.response import RespData
from fastapi import Request, status
from fastapi.responses import Response, JSONResponse
from pathlib import PurePosixPath
router = APIRouter()
authority_service = authorityService()


@router.api_route(
    "/dynames/v1/authority/login", methods=["OPTIONS", "POST"], tags=["login"]
)
async def loginRouter(userName: str, password: str, response: Response, request: Request):
    logger.info(f"get request:/dynames/v1/authority/login")
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent", "")
    
    try:
        payload = authority_service.login(userName, password)
    except Exception as e:
        # 处理登录异常（账户锁定、密码过期等）
        error_message = str(e)
        logger.warning(f"登录失败: {error_message}")
        
        # 判断是否是密码过期错误
        error_code = "401"
        if "密码已过期" in error_message:
            error_code = "480"
        
        # 记录登录失败的安全审计日志
        try:
            from services.security_audit_service import SecurityAuditService
            from models.input.security_audit_input import SecurityAuditLogInput
            
            tenant_id = "unknown"
            try:
                from models.entity.user_entity import UserEntity
                from lib.db.pg_orm import postgres_utils
                user_condition = [UserEntity.Email == userName, UserEntity.Status == 1]
                user_info = postgres_utils.get_unique(UserEntity, user_condition)
                if user_info:
                    tenant_id = user_info.TenantId
            except Exception:
                pass
            
            security_audit_service = SecurityAuditService()
            audit_input = SecurityAuditLogInput(
                tenantId=tenant_id,
                userId=None,
                userName=userName,
                eventType="LOGIN_FAILED",
                eventLevel="MEDIUM",
                eventDetail=f"登录失败: {error_message}",
                ipAddress=ip_address,
                userAgent=user_agent
            )
            security_audit_service.create_security_audit_log(audit_input)
        except Exception as audit_e:
            logger.error(f"记录登录失败安全审计日志失败: {str(audit_e)}", exc_info=True)
        
        resp = RespData().fail(
            errorCode=error_code, 
            errorMessage=error_message
        )
        return resp
    
    if payload is None:
        # 记录登录失败的安全审计日志
        try:
            from services.security_audit_service import SecurityAuditService
            from models.input.security_audit_input import SecurityAuditLogInput
            
            # 尝试从用户名获取租户ID（如果用户名是邮箱，可能包含租户信息）
            # 如果无法获取，使用默认值
            tenant_id = "unknown"
            try:
                # 尝试查询用户信息以获取租户ID
                from models.entity.user_entity import UserEntity
                from lib.db.pg_orm import postgres_utils
                user_condition = [UserEntity.Email == userName, UserEntity.Status == 1]
                user_info = postgres_utils.get_unique(UserEntity, user_condition)
                if user_info:
                    tenant_id = user_info.TenantId
            except Exception:
                # 如果查询失败，使用unknown
                pass
            
            logger.info(f"记录登录失败安全审计日志: userName={userName}, tenantId={tenant_id}, ip={ip_address}")
            security_audit_service = SecurityAuditService()
            audit_input = SecurityAuditLogInput(
                tenantId=tenant_id,
                userId=None,
                userName=userName,
                eventType="LOGIN_FAILED",
                eventLevel="MEDIUM",
                eventDetail=f"登录失败: 用户名或密码错误",
                ipAddress=ip_address,
                userAgent=user_agent
            )
            result = security_audit_service.create_security_audit_log(audit_input)
            if result.code == "200":
                logger.info(f"登录失败安全审计日志记录成功")
            else:
                logger.error(f"登录失败安全审计日志记录失败: {result.message}")
        except Exception as e:
            logger.error(f"记录登录失败安全审计日志失败: {str(e)}", exc_info=True)
        
        resp = RespData().fail(
            errorCode="401", errorMessage="Username or Password is incorrect"
        )
    else:
        # 检查 payload 是否是 loginView 对象
        if payload is None or not hasattr(payload, 'token'):
            logger.error(f"登录返回的 payload 格式错误: {type(payload)}")
            resp = RespData().fail(
                errorCode="500", 
                errorMessage="登录返回数据格式错误"
            )
            return resp
        
        # 记录登录成功的安全审计日志（可选，通常只记录失败）
        # 如果需要记录成功登录，可以取消下面的注释
        # try:
        #     from services.security_audit_service import SecurityAuditService
        #     from models.input.security_audit_input import SecurityAuditLogInput
        #     security_audit_service = SecurityAuditService()
        #     audit_input = SecurityAuditLogInput(
        #         tenantId=payload.tenant_id,
        #         userId=int(payload.user_id),
        #         userName=payload.user_name,
        #         eventType="LOGIN_SUCCESS",
        #         eventLevel="LOW",
        #         eventDetail=f"登录成功",
        #         ipAddress=ip_address,
        #         userAgent=user_agent
        #     )
        #     security_audit_service.create_security_audit_log(audit_input)
        # except Exception as e:
        #     logger.error(f"记录登录成功安全审计日志失败: {str(e)}")
        
        resp_obj = RespData()
        resp = resp_obj.success(data=payload.model_dump() if hasattr(payload, 'model_dump') else payload.__dict__)
        logger.info(f"payload in router {payload}")
        response.headers["Authorization"] = payload.token
        logger.info(f"resp in router {resp}")
    return resp



@router.api_route(
    "/dynames/v1/authority/validateToken",
    methods=["OPTIONS", "POST"],
    tags=["authority"],
)
async def loginRouter(token: str):
    logger.info(f"get request:/dynames/v1/authority/validateToken")
    payload = authority_service.validate_token(token)
    resp_obj = RespData()
    resp = resp_obj.success(data=payload)
    return resp


@router.api_route(
    "/dynames/v1/demoLogin", methods=["OPTIONS", "GET", "POST"], tags=["authority"]
)
async def demo_login(username: str, password: str):
    logger.info(f"get request:/dynames/v1/demoLogin")
    payload = authority_service.demo_login(username, password)

    resp_obj = RespData()
    resp = resp_obj.success(data=payload)
    return resp
import re
# 允许的静态前缀；按需增减
# 允许直接放行的文件后缀（全部小写写在 set 里）
ALLOWED_SUFFIXES = {
    ".js", ".css", ".map",          # 前端资源
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",  # 字体
    ".ico", ".json"        # favicon、manifest、robots
}

# # middleware filter function
async def auth_middleware(request: Request, call_next):
    # logger.info(f"get request:{request.url.path}")
    # validate all request except login
    path = request.url.path
    avoid_list = [
        "/dynames/v1/user/updatePassword",
        "/dynames/v1/authority/login",
        "/dynames/v1/authority/msSsoLogin",
        "/dynames/v1/authority/validateToken",
        "/dynames/v1/demoLogin",
        "/WW_verify_AONihM5IyYbPiz4q.txt",
        "/WW_verify_CatWiiJhv9SCger4.txt",
        "/dynames/v1/test/mjn",
    ]
    suffix = PurePosixPath(path.rstrip("/")).suffix.lower()
    if request.method == "OPTIONS":
        response = await call_next(request)
        return response
   

    # ===== 1) 静态文件放行 =====
    elif suffix in ALLOWED_SUFFIXES  or path =='/':
        return await call_next(request)

    elif path in avoid_list :
        return await call_next(request)
    else:
        token = request.headers.get("Authorization")
        payload = token_util.validate_token(token)
        if payload is None:
            logger.info("token is invalid")
            headers = {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": "true",
            }
            return JSONResponse(RespData().fail401(), headers=headers)

        tenant_status = token_util.validate_subscription(payload)

        if tenant_status != '1' and tenant_status!=1:
            logger.info("No valid subscription")
            tenant_status_name = TenantStatus(tenant_status).name
            return JSONResponse(RespData(data=tenant_status_name).fail400())
        else:
            logger.info("token is valid")
            logger.info(payload)
            request.state.tenantId = payload["TenantId"]
            request.state.userId = payload["UserId"]
            request.state.userName = payload.get("UserName", None)  # 添加用户名
            response = await call_next(request)
            return response
