from fastapi import APIRouter, Request, Query
from models.response import RespData
from models.input.security_config_input import SecurityConfigInput
from services.security_config_service import SecurityConfigService
from loguru import logger

router = APIRouter()
security_config_service = SecurityConfigService()


@router.api_route('/dynames/v1/security/GetSecurityConfig', tags=['security'], methods=["OPTIONS", "GET"])
async def getSecurityConfig(request: Request):
    """
    获取安全配置（全账号通用）
    
    返回安全配置信息，如果不存在则返回默认配置
    """
    logger.info("get request:/dynames/v1/security/GetSecurityConfig")
    try:
        result = security_config_service.get_security_config()
        return result
        
    except Exception as e:
        logger.error(f"获取安全配置失败: {str(e)}", exc_info=True)
        return RespData().fail(errorCode='500', errorMessage=f'获取安全配置失败: {str(e)}')


@router.api_route('/dynames/v1/security/UpdateSecurityConfig', tags=['security'], methods=["OPTIONS", "POST"])
async def updateSecurityConfig(request: Request, data: SecurityConfigInput):
    """
    更新安全配置（全账号通用）
    
    更新安全配置信息，如果不存在则自动创建
    
    请求体示例:
    {
        "minPasswordLength": 8,
        "requireUppercase": true,
        "requireLowercase": true,
        "requireNumbers": true,
        "requireSpecialChars": true,
        "passwordExpirationDays": 90,
        "maxLoginAttempts": 5,
        "accountLockoutDuration": 30,
        "sessionTimeout": 120,
        "enableTwoFactorAuth": false,
        "enableDataEncryption": true,
        "updatedUserId": 123
    }
    """
    logger.info("get request:/dynames/v1/security/UpdateSecurityConfig")
    try:
        user_id = getattr(request.state, 'userId', None)
        
        # 如果没有提供 updatedUserId，使用当前用户ID
        if data.updatedUserId is None and user_id:
            data.updatedUserId = user_id
        
        result = security_config_service.update_security_config(data)
        return result
        
    except Exception as e:
        logger.error(f"更新安全配置失败: {str(e)}", exc_info=True)
        return RespData().fail(errorCode='500', errorMessage=f'更新安全配置失败: {str(e)}')

