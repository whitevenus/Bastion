from typing import Callable
from sqlalchemy import and_

def where_context(*clauses) -> Callable:
    def _wrapper():
        # 直接返回用户条件，不添加任何自动过滤(如果后续添加诸如租户、环境等自动过滤，需要修改这里)
        return and_(*clauses) if clauses else None
    return _wrapper