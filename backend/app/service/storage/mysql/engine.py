from urllib.parse import quote_plus
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config.env import MysqlConfig
from app.config.singleton import Singleton


class AsyncMySqlEngine(metaclass=Singleton):

    def __init__(self, echo: bool = None):
        self.default = None
        self.engines = {}
        self.echo = MysqlConfig.echo if echo is None else echo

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
            pool_size=MysqlConfig.pool_size,
            max_overflow=MysqlConfig.pool_max_overflow,
            pool_timeout=MysqlConfig.pool_timeout,
            pool_recycle=MysqlConfig.pool_recycle,
            echo=self.echo
        )

    def get_engine(self):
        """
        获取默认引擎（不包含数据库名的 URI）
        用于需要手动指定数据库的场景
        """
        if self.default is None:
            self.default = self._create_engine(f"mysql+asyncmy://{MysqlConfig.username}:{quote_plus(MysqlConfig.password)}@{MysqlConfig.host}:{MysqlConfig.port}/{MysqlConfig.database}")
        return self.default
    
    def get_engine_for_database(self, database_name: str):
        """
        获取包含数据库名的引擎
        用于直接操作指定数据库的场景
        """
        if database_name not in self.engines:
            db_url = f"mysql+asyncmy://{MysqlConfig.username}:{quote_plus(MysqlConfig.password)}@{MysqlConfig.host}:{MysqlConfig.port}/{database_name}"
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


