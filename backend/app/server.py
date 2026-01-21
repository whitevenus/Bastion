from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.config.env import AppConfig, get_settings
from app.exceptions.handle import handle_exception
from app.middlewares.handle import handle_middleware
from app.sub_applications.handle import handle_sub_applications
from app.utils.log_util import get_logger

from app.api.base_controller import baseController
from app.api.flows_controller import flowsController
from app.api.flow_controller import flowController

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 获取环境变量配置信息
    get_settings()
    logger.info(f"{AppConfig.name}启动成功")
    yield
    logger.info(f"{AppConfig.name}关闭成功")
    

# 初始化FastAPI对象
app = FastAPI(
    title=AppConfig.name,
    description=f"{AppConfig.name}接口文档",
    version=AppConfig.version,
    docs_url=None,
    debug=AppConfig.debug,
    lifespan=lifespan,
)

# 挂载子应用
handle_sub_applications(app)
# 加载中间件处理方法
handle_middleware(app)
# 加载异常处理方法
handle_exception(app)

v1_prefix = "/api/v1"

controller_list = [
    {
        "router": baseController,
        "prefix": ""
    },
    {
        "router": flowsController,
        "prefix": v1_prefix
    },
    {
        "router": flowController,
        "prefix": v1_prefix
    }
]

for controller in controller_list:
    app.include_router(
        router=controller.get("router"),
        prefix=controller.get("prefix"),
    )