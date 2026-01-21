import sys
from pathlib import Path
from loguru import logger as _logger

from app.config.env import AppConfig, LoggerConfig
from app.config.singleton import Singleton

# 设置默认的 name 字段，避免未绑定时出错
_logger = _logger.patch(lambda record: record["extra"].setdefault("name", record["name"]))


class AppLogger(metaclass=Singleton):
    """日志系统"""

    def __init__(self):
        """初始化日志系统"""
        self.__configure_logger()

    @classmethod
    def __configure_logger(cls):
        """配置日志系统"""
        _logger.remove()
        cls.__add_console_handler()
        cls.__add_file_handler()

    @staticmethod
    def __add_console_handler():
        """添加控制台日志处理器"""
        console_format = (
            "<c>{extra[name]: <30}</c> | "
            "<g>{time:YYYY-MM-DD HH:mm:ss}</g> | "
            "<level>{level: <8}</level> | "
            "<c>{function}:{line}</c> - "
            "<level>{message}</level>"
        )
        _logger.add(
            sink=sys.stderr,
            format=console_format,
            level=LoggerConfig.console_level,
            colorize=LoggerConfig.console_color,
            enqueue=True,  # 线程安全
            backtrace=True, # 回溯，显示错误堆栈
            diagnose=True, # 诊断，显示错误诊断信息
        )

    @staticmethod
    def __add_file_handler():
        """添加文件日志处理器"""
        log_dir = Path(LoggerConfig.dir)
        log_dir.mkdir(exist_ok=True)

        file_format = (
            "{extra[name]: <30} | "
            "{time:YYYY-MM-DD HH:mm:ss} | "
            "{level: <8} | "
            "{function}:{line} - "
            "{message}"
        )

        _logger.add(
            sink=log_dir / f"{AppConfig.name}_{{time:YYYY-MM-DD}}.log",
            rotation="00:00",
            retention=f"{LoggerConfig.retention_days} days",
            level=LoggerConfig.file_level,
            format=file_format,
            encoding="utf-8",
            enqueue=True,
            backtrace=True,
            diagnose=True,
        )


def get_logger(name: str):
    """
    获取日志记录器实例
    
    Args:
        name: 日志记录器名称，通常使用 __name__
    
    Returns:
        loguru.logger: 配置好的日志记录器实例
        
    Example:
        >>> from app.utils.log_util import get_logger
        >>> logger = get_logger(__name__)
        >>> logger.info("这是一条日志")
    """
    # 确保日志系统已初始化
    AppLogger()
    
    # 返回绑定模块名称的 logger
    return _logger.bind(name=name)