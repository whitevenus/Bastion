import argparse
from functools import lru_cache
import os
import sys
from typing import Any, Self
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.exceptions.exception import ConfigException


class AppSettings(BaseSettings):
    """
    应用配置
    """

    env: str | None = Field(None, description="应用环境")
    name: str = Field("Bastion", description="应用名称")
    host: str = Field("0.0.0.0", description="应用主机")
    port: int | None = Field(None, description="应用端口")
    version: str = Field("1.0.0", description="应用版本")
    reload: bool | None = Field(None, description="是否自动重新加载")
    debug: bool | None = Field(None, description="是否启用调试模式")
    timezone: str = Field("Asia/Shanghai", description="时区")
    
    @model_validator(mode="after")
    def check_required_fields(self) -> Self:
        if self.env is None:
            raise ConfigException(message="应用环境不能为空, 请在环境变量中添加 APP__ENV 配置")
        if self.port is None:
            raise ConfigException(message="应用端口不能为空, 请在环境变量中添加 APP__PORT 配置")
        if self.reload is None:
            raise ConfigException(message="是否自动重新加载不能为空, 请在环境变量中添加 APP__RELOAD 配置")
        if self.debug is None:
            raise ConfigException(message="是否启用调试模式不能为空, 请在环境变量中添加 APP__DEBUG 配置")
        return self
    
    
class CrossOriginSettings(BaseSettings):
    """
    跨域配置
    """

    allow_origins: list[str] = Field(["*"], description="允许的跨域来源")
    allow_credentials: bool = Field(True, description="是否允许携带凭证")
    allow_methods: list[str] = Field(["*"], description="允许的请求方法")
    allow_headers: list[str] = Field(["*"], description="允许的请求头")
    


class LoggerSettings(BaseSettings):
    """
    日志配置
    """

    dir: str = Field("logs", description="日志目录")
    retention_days: int = Field(30, description="日志保留天数")
    console_level: str = Field("DEBUG", description="控制台日志级别")
    file_level: str = Field("INFO", description="文件日志级别")
    console_color: bool = Field(True, description="控制台日志是否启用颜色")

    @model_validator(mode="after")
    def check_required_fields(self) -> Self:
        if self.dir is None:
            raise ConfigException(message="日志目录不能为空, 请在环境变量中添加 LOG__DIR 配置")
        if self.retention_days is None:
            raise ConfigException(message="日志保留天数不能为空, 请在环境变量中添加 LOG__RETENTION_DAYS 配置")
        return self


class FileSettings(BaseSettings):
    """
    文件配置
    """

    PREFIX: str = "/file"
    UPLOAD_PATH: str = "file/upload"
    DOWNLOAD_PATH: str = "file/download"

    def __init__(self, **values: Any):
        super().__init__(**values)
        if not os.path.exists(self.UPLOAD_PATH):
            os.makedirs(self.UPLOAD_PATH)
        if not os.path.exists(self.DOWNLOAD_PATH):
            os.makedirs(self.DOWNLOAD_PATH)
            

class MysqlSettings(BaseSettings):
    """
    MySQL数据库配置
    """

    host: str | None = Field(None, description="数据库地址")
    port: int | None = Field(None, description="数据库端口")
    username: str | None = Field(None, description="数据库用户名")
    password: str | None = Field(None, description="数据库密码")
    database: str | None = Field(None, description="数据库名称")
    echo: bool = Field(False, description="是否打印 SQL")
    pool_max_overflow: int = Field(20, description="数据库连接池最大溢出连接数")
    pool_size: int = Field(30, description="数据库连接池连接数")
    pool_recycle: int = Field(1800, description="数据库连接池回收时间")
    pool_timeout: int = Field(60, description="数据库连接池超时时间")
    
    @model_validator(mode="after")
    def check_required_fields(self) -> Self:
        if self.host is None:
            raise ConfigException(message="数据库地址不能为空, 请在环境变量中添加 MYSQL__HOST 配置")
        if self.port is None:
            raise ConfigException(message="数据库端口不能为空, 请在环境变量中添加 MYSQL__PORT 配置")
        if self.username is None:
            raise ConfigException(message="数据库用户名不能为空, 请在环境变量中添加 MYSQL__USERNAME 配置")
        if self.password is None:
            raise ConfigException(message="数据库密码不能为空, 请在环境变量中添加 MYSQL__PASSWORD 配置")
        if self.database is None:
            raise ConfigException(message="数据库名称不能为空, 请在环境变量中添加 MYSQL__DATABASE 配置")
        return self
    
class Settings(BaseSettings):
    """主配置类，汇集所有配置项。"""

    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        # 允许大小写不敏感的环境变量
        case_sensitive=False,
        extra="ignore",
        env_nested_delimiter="__",
    )

    # --- 嵌套配置 ---
    APP: AppSettings
    CORS: CrossOriginSettings = CrossOriginSettings()
    LOG: LoggerSettings
    FILE: FileSettings = FileSettings()
    MYSQL: MysqlSettings


@lru_cache
def get_settings() -> Settings:
    """
    创建并返回一个配置实例。

    使用 @lru_cache 装饰器实现以下目标：
    1. 性能: 配置只在应用启动时被加载和解析一次，而不是在每个请求中。
    2. 一致性 (单例): 应用的任何部分调用此函数都将获得完全相同的配置对象实例。

    这意味着，如果在应用运行时更改了 .env 文件，则需要重启应用才能使更改生效。
    """

    if "uvicorn" in sys.argv[0]:
        # 使用uvicorn启动时，命令行参数需要按照uvicorn的文档进行配置，无法自定义参数
        pass
    else:
        parser = argparse.ArgumentParser(description="命令行参数")
        parser.add_argument("--env", type=str, default="", help="运行环境")
        args = parser.parse_args()
        os.environ["APP_ENV"] = args.env if args.env else "dev"
    
    # 读取运行环境
    run_env = os.environ.get("APP_ENV", "")
    print(f"运行环境：{run_env}")
    # 从 .env 文件加载配置
    env_file = ".env.dev"
    if run_env != "":
        env_file = f".env.{run_env}"
    settings = Settings(_env_file=env_file) 
    print(f"成功加载 '{env_file}' 环境配置 for {settings.APP.name}")
    
    return settings


# 实例化获取配置类
settings = get_settings()
# 应用配置
AppConfig = settings.APP
# 跨域配置
CrossOriginConfig = settings.CORS
# 日志配置
LoggerConfig = settings.LOG
# 文件配置
FileConfig = settings.FILE
# MySQL配置
MysqlConfig = settings.MYSQL