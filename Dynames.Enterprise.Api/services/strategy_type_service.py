from datetime import datetime
import pytz
# from lib.db.sqlserver_orm import sqlserver_utils
from lib.db.pg_orm import PostgresORM

from models.entity.strategy.strategy_type_entity import StrategyTypeEntity
from typing import List, Dict, Any, Optional
from loguru import logger


from decimal import Decimal
import json
from sqlalchemy import (
    select,          # 2.0 style 查询语句构造器
    func,            # SQL 聚合 / 内建函数，如 func.count、func.max
    case,            # 构造 CASE … WHEN …
    literal_column,  # 直接插入字面量列（字符串带引号、不会绑定参数）
)
from sqlalchemy.orm import (
    joinedload,      # 立即联表加载（JOIN）
    selectinload,    # “in-query” 批量加载，避免 N+1
)

class StrategyTypeService:
    """Encapsulates CRUD + tree building logic."""

    def __init__(self, orm: Optional[PostgresORM] = None):
        self.orm = orm

    # ——— CRUD ———
    def create(
        self,
        *,
        tenant_id: Optional[str],
        level_name: str,
        parent_id: Optional[int] = None,
        level: Optional[int] = None,
    ) -> StrategyTypeEntity:
        entity = StrategyTypeEntity(
            TenantId=tenant_id,
            LevelName=level_name,
            ParentId=parent_id,
            Level=level,
        )
        return self.orm.insert(entity)

    def update(self, id_: int, **patch) -> StrategyTypeEntity:
        entity: StrategyTypeEntity = self.orm.get_by_id(StrategyTypeEntity, id_)
        for k, v in patch.items():
            if v is not None and hasattr(entity, k):
                setattr(entity, k, v)
        return self.orm.update(entity)

    def delete(self, id_: int) -> None:
        entity = self.orm.get_by_id(StrategyTypeEntity, id_)
        self.orm.delete(entity)

    def get(self, id_: int) -> StrategyTypeEntity:
        return self.orm.get_by_id(StrategyTypeEntity, id_)

    def list(self, tenant_id: Optional[str] = None) -> List[StrategyTypeEntity]:
        filters = []
        if tenant_id is not None:
            filters.append(StrategyTypeEntity.TenantId == tenant_id)
        return self.orm.filter(
            StrategyTypeEntity,
            filters=filters,
            order_by=[StrategyTypeEntity.Level.asc(), StrategyTypeEntity.Id.asc()],
        )

    # ——— Tree builder ———
    def get_tree(self, tenant_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return hierarchical data ready for `<el-cascader>` / `<a-tree>` components."""
        nodes = self.list(tenant_id=tenant_id)

        # 1️⃣  build flat map {Id: {...}}
        node_map: Dict[int, Dict[str, Any]] = {
            n.Id: {"value": str(n.Id), "label": n.LevelName, "children": []}
            for n in nodes
        }

        # 2️⃣  attach to parent or promote to root‑list
        roots: List[Dict[str, Any]] = []
        for n in nodes:
            current = node_map[n.Id]
            if n.ParentId and n.ParentId in node_map:
                node_map[n.ParentId]["children"].append(current)
            else:
                roots.append(current)

        # 3️⃣  sort children (optional, by value)
        self._sort_children(roots)
        return roots

    @staticmethod
    def _sort_children(nodes: List[Dict[str, Any]]):
        nodes.sort(key=lambda x: x["value"])
        for n in nodes:
            if n["children"]:
                StrategyTypeService._sort_children(n["children"])
