from typing import Optional
from app.service.domain.flow import FlowRecord
from app.service.storage.pgsql.mapping.workflow_mapping import map_to_workflow_table
from app.service.storage.pgsql.schema.table import WorkflowTable
from app.service.storage.pgsql.service.table_service import TableService
from app.service.storage.pgsql.service.table_filter import where_context
from app.service.storage.pgsql.utils.select_result import SelectResult
from app.utils.log_util import get_logger


logger = get_logger(__name__)


class WorkflowService(TableService):
    """
    工作流服务

    使用方式：
    1. 使用默认数据库:
       ws = WorkflowService()
       ws.set_engine(host="localhost", port=5432, username="user", password="pass", database_name="db")

    2. 指定数据库名:
       ws = WorkflowService(database_name="my_database")
       ws.set_engine(host="localhost", port=5432, username="user", password="pass", database_name="db")
    """

    def __init__(self, database_name: str = None):
        super().__init__(database_name)

    async def load_by_id(self, workflow_id):
        return await self._load_by_id(WorkflowTable, primary_id=workflow_id)

    async def load_all(
        self, columns=None, limit: int = None, offset: int = None
    ) -> SelectResult:
        return await self._load_all(
            WorkflowTable, columns=columns, limit=limit, offset=offset
        )

    async def load_all_by_type(
        self, wf_type: str, columns=None, limit: int = None, offset: int = None
    ) -> SelectResult:
        where = where_context(WorkflowTable.type == wf_type)

        return await self._select_query(
            WorkflowTable,
            columns=columns,
            where=where,
            order_by=WorkflowTable.name,
            limit=limit,
            offset=offset,
            one_record=False,
        )

    async def count_all(self) -> int:
        return await self._count_all(WorkflowTable)

    async def count_all_by_type(self, wf_type: str) -> int:
        where = where_context(WorkflowTable.type == wf_type)
        result = await self._count(WorkflowTable, where=where)
        return result.one_or_none()

    async def insert(self, workflow: FlowRecord):
        return await self._replace(WorkflowTable, map_to_workflow_table(workflow))

    async def update_by_id(self, workflow_id: str, new_data: dict) -> Optional[str]:
        return await self._update_by_id(WorkflowTable, primary_id=workflow_id, new_data=new_data)

    async def delete_by_id(self, workflow_id: str) -> bool:
        """根据ID删除工作流"""
        return await self._delete_by_id(WorkflowTable, primary_id=workflow_id)
