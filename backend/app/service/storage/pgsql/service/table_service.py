from typing import Callable, Optional, Type

from sqlalchemy import Column, inspect, update, delete
from sqlalchemy.dialects.postgresql import insert
from app.service.storage.pgsql.query_service import PgSqlQuery
from app.service.storage.pgsql.schema.table import Base
from app.service.storage.pgsql.service.table_filter import where_context
from app.service.storage.pgsql.utils.select_result import SelectResult
from app.utils.log_util import get_logger
from app.config.singleton import Singleton

logger = get_logger(__name__)


class TableService(metaclass=Singleton):
    def __init__(self, database_name: str = None):
        self.client = None
        self.engine = None

    def set_engine(self, host: str, port: int, username: str, password: str, database_name: str = None):
        """设置数据库引擎"""
        from app.service.storage.pgsql.engine import AsyncPgSqlEngine
        self.client = AsyncPgSqlEngine()
        if database_name:
            self.engine = self.client.get_engine_for_database(host, port, username, password, database_name)
        else:
            self.engine = self.client.get_engine(host, port, username, password, database_name)

    async def _count(self, table: Type[Base], where: Callable = None):
        local_session = self.client.get_session_factory(self.engine)
        async with local_session() as session:
            async with session.begin():
                resource = PgSqlQuery(session)
                return await resource.count(table, where=where)

    async def _count_all(self, table: Type[Base]) -> int:
        result = await self._count(table, where=None)
        return result.one_or_none()

    async def _load_by_id(self, table: Type[Base], primary_id: str) -> SelectResult:
        return await self._select_query(table, where=where_context(table.id == primary_id), one_record=True)

    async def _load_all(
        self, table, limit: int = None, offset: int = None, columns=None, order_by=None
    ) -> SelectResult:
        if order_by is None:
            order_by = table.name

        return await self._select_query(
            table,
            where=None,
            order_by=order_by,
            columns=columns,
            limit=limit,
            offset=offset,
        )

    async def _select_query(
        self,
        table: Type[Base],
        columns=None,
        where: Callable = None,
        order_by: Column = None,
        limit: int = None,
        offset: int = None,
        distinct: bool = False,
        one_record: bool = False,
    ) -> SelectResult:
        local_session = self.client.get_session_factory(self.engine)
        async with local_session() as session:
            async with session.begin():
                resource = PgSqlQuery(session)
                result = await resource.select(
                    table, columns, where, order_by, limit, offset, distinct
                )
                if one_record:
                    return SelectResult(result.one_or_none())
                return SelectResult(result.all())

    async def _replace(self, table: Type[Base], instance: Base) -> Optional[str]:
        """更新或插入数据：如果数据存在，则更新，否则插入

        该方法的作用是实现"幂等保存"：无论该对象在数据库中是否已经存在，调用此方法后，数据库中的数据都会与传入的对象状态保持一致，而不会因为主键冲突导致报错。
        """
        local_session = self.client.get_session_factory(self.engine)
        async with local_session() as session:
            async with session.begin():
                data = {c.key: getattr(instance, c.key) for c in inspect(instance).mapper.column_attrs}
                stmt = insert(table).values(**data)
                primary_keys = [key.name for key in inspect(table).primary_key]
                update_dict = {key: value for key, value in data.items() if key not in primary_keys}
                upsert_stmt = stmt.on_conflict_do_update(
                    index_elements=[table.id],
                    set_=update_dict
                )

                await session.execute(upsert_stmt)
                await session.commit()

                return getattr(instance, 'id', None)

    async def _update_by_id(self, table: Type[Base], primary_id: str, new_data: dict) -> Optional[str]:
        local_session = self.client.get_session_factory(self.engine)
        where = where_context(table.id == primary_id)

        async with local_session() as session:
            async with session.begin():
                stmt = (
                    update(table)
                    .where(where)
                    .values(**new_data)
                )
                await session.execute(stmt)
                await session.commit()
                return primary_id

    async def _delete_by_id(self, table: Type[Base], primary_id: str) -> bool:
        """根据主键删除记录"""
        local_session = self.client.get_session_factory(self.engine)
        where = where_context(table.id == primary_id)

        async with local_session() as session:
            async with session.begin():
                stmt = delete(table).where(where)
                result = await session.execute(stmt)
                await session.commit()
                return result.rowcount > 0
