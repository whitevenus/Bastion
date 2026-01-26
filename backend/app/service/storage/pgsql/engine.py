from urllib.parse import quote_plus
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config.singleton import Singleton


class AsyncPgSqlEngine(metaclass=Singleton):

    def __init__(self, echo: bool = None):
        self.default = None
        self.engines = {}
        self.echo = False if echo is None else echo

    @staticmethod
    def get_session_factory(async_engine):
        """返回 sessionmaker 工厂，用于创建 AsyncSession"""
        return sessionmaker(
            bind=async_engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    def _create_engine(self, database_url: str):
        """创建引擎的公共方法"""
        return create_async_engine(
            database_url,
            pool_size=10,
            max_overflow=20,
            pool_timeout=30,
            pool_recycle=3600,
            echo=self.echo
        )

    def get_engine(self, host: str, port: int, username: str, password: str, database: str):
        """
        获取默认引擎

        Args:
            host: 数据库主机
            port: 数据库端口
            username: 数据库用户名
            password: 数据库密码
            database: 数据库名称

        Returns:
            AsyncEngine: SQLAlchemy 异步引擎实例
        """
        if self.default is None:
            db_url = f"postgresql+asyncpg://{username}:{quote_plus(password)}@{host}:{port}/{database}"
            self.default = self._create_engine(db_url)
        return self.default

    def get_engine_for_database(self, host: str, port: int, username: str, password: str, database_name: str):
        """
        获取包含数据库名的引擎

        Args:
            host: 数据库主机
            port: 数据库端口
            username: 数据库用户名
            password: 数据库密码
            database_name: 数据库名称

        Returns:
            AsyncEngine: SQLAlchemy 异步引擎实例
        """
        if database_name not in self.engines:
            db_url = f"postgresql+asyncpg://{username}:{quote_plus(password)}@{host}:{port}/{database_name}"
            self.engines[database_name] = self._create_engine(db_url)
        return self.engines[database_name]

    async def dispose_all(self):
        """释放所有引擎的连接池"""
        if self.default:
            await self.default.dispose()
            self.default = None
        for engine in self.engines.values():
            await engine.dispose()
        self.engines.clear()
