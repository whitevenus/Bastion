from typing import Callable
from sqlalchemy import and_


def where_context(*clauses) -> Callable:
    def _wrapper():
        return and_(*clauses) if clauses else None
    return _wrapper
