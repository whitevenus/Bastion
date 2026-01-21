from typing import Optional
from fastapi import APIRouter

from app.service.storage.mysql.service.workflow_service import WorkflowService
from app.service.storage.mysql.mapping.response_mapping import get_grouped_result
from app.service.storage.mysql.mapping.workflow_mapping import map_to_workflow_record_meta


flowsController = APIRouter(
    prefix="/flows",
    tags=["flows"]
)


@flowsController.get("/entity")
async def get_flows(type: Optional[str] = None, limit: int = 10, offset: int = 0):
    """
    Returns workflows grouped according to given query (str), limit (int) and offset (int) parameters
    """
    ws = WorkflowService()
    if type is None:
        records = await ws.load_all(limit=limit, offset=offset)
        total = await ws.count_all()
    else:
        records = await ws.load_all_by_type(wf_type=type, limit=limit, offset=offset)
        total = await ws.count_all_by_type(wf_type=type)

    return get_grouped_result("Workflows", records, map_to_workflow_record_meta, total=total)

