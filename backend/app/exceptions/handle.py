
from fastapi import FastAPI, Request
from app.exceptions.exception import ConfigException
from app.utils.log_util import get_logger
from app.utils.response_util import ResponseUtil


logger = get_logger(__name__)



def handle_exception(app: FastAPI):
    """
    全局异常处理
    """

    # 自定义配置异常处理
    @app.exception_handler(ConfigException)
    async def config_exception_handler(request: Request, exc: ConfigException):
        logger.error(exc.message)
        return ResponseUtil.error(data=exc.data, msg=exc.message)