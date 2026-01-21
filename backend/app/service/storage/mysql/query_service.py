from typing import Type, Any, Callable, Optional

from app.service.storage.mysql.schema.table import Base
from sqlalchemy import Column, Select, ChunkedIteratorResult, func, select


class MySqlQueryResult:
    """
    Standardizes the output form MysqlQuery
    """

    def __init__(self, data):
        self.data = data

    def all(self):
        if isinstance(self.data, ChunkedIteratorResult):
            return self.data.scalars().all()
        else:
            return self.data

    def one_or_none(self):
        if isinstance(self.data, ChunkedIteratorResult):
            return self.data.scalars().one_or_none()
        else:
            return self.data[0] if self.data else None

    def one(self):
        if isinstance(self.data, ChunkedIteratorResult):
            return self.data.scalars().one()
        else:
            return self.data[0]

    def empty(self) -> bool:
        if isinstance(self.data, ChunkedIteratorResult):
            return self.data.first() is None
        else:
            return not bool(self.data)

class MysqlQuery:

    def __init__(self, session):
        self.session = session
        
    @staticmethod
    def _count_clause(table: Type[Base], where: Optional[Callable] = None) -> Select[Any]:

        # Count
        _select = select(func.count())

        if where is not None:
            _select = _select.where(where())

        return _select.select_from(table)

    @staticmethod
    def _select_clause(table: Type[Base],
                       columns=None,
                       where: Optional[Callable] = None,
                       order_by: Column = None,
                       limit: int = None,
                       offset: int = None,
                       distinct: bool = False) -> Select[Any]:

        if columns is not None:
            _select = select(*columns)
        else:
            _select = select(table)

        if distinct:
            _select = _select.distinct()

        if where is not None:
            _select = _select.where(where())

        if order_by is not None:
            _select = _select.order_by(order_by)

        if limit:
            _select = _select.limit(limit)

            if offset:
                _select = _select.offset(offset)

        return _select

    async def select(self,
                     table: Type[Base],
                     columns=None,
                     where: Optional[Callable] = None,
                     order_by: Column = None,
                     limit: int = None,
                     offset: int = None,
                     distinct: bool = False) -> MySqlQueryResult:

        query = self._select_clause(table,
                                    columns,
                                    where,
                                    order_by,
                                    limit,
                                    offset,
                                    distinct)

        return MySqlQueryResult(await self.session.execute(query))

    
    async def count(self,
                    table: Type[Base],
                    where: Optional[Callable] = None):

        query = self._count_clause(table, where)

        return MySqlQueryResult(await self.session.execute(query))