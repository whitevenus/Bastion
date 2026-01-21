from app.service.domain.flow import FlowRecord
from app.service.storage.mysql.schema.table import WorkflowTable
from app.service.storage.mysql.mapping.utils import split_list



def map_to_workflow_table(flow_record: FlowRecord) -> WorkflowTable:
    """将 FlowRecord 映射为 WorkflowTable"""
    return WorkflowTable(
        id=flow_record.id,
        name=flow_record.name,
        description=flow_record.description,
        type=flow_record.type,
        tags=",".join(flow_record.tags) if flow_record.tags else "",
        draft=flow_record.draft,
        status=flow_record.status,
        lock=flow_record.lock,
        created_at=flow_record.created_at,
        created_by=flow_record.created_by,
        updated_at=flow_record.updated_at,
        updated_by=flow_record.updated_by,
        published_at=flow_record.published_at,
    )


def map_to_workflow_record(workflow_table: WorkflowTable) -> FlowRecord:
    """将 WorkflowTable 映射为 FlowRecord"""
    return FlowRecord(
        id=workflow_table.id,
        name=workflow_table.name,
        description=workflow_table.description,
        type=workflow_table.type,
        tags=split_list(workflow_table.tags),
        draft=workflow_table.draft,
        status=workflow_table.status or 'draft',
        lock=workflow_table.lock,
        created_at=workflow_table.created_at,
        created_by=workflow_table.created_by,
        updated_at=workflow_table.updated_at,
        updated_by=workflow_table.updated_by,
        published_at=workflow_table.published_at,
        running=workflow_table.running
    )


def map_to_workflow_record_meta(workflow_table: WorkflowTable) -> dict:
    """将 WorkflowTable 映射为列表元数据字典"""
    return {
        "id": workflow_table.id,
        "name": workflow_table.name or "",
        "description": workflow_table.description or "",
        "type": workflow_table.type or "schedule_once",
        "tags": split_list(workflow_table.tags),
        "status": workflow_table.status or "draft",
        "created_at": workflow_table.created_at.isoformat() if workflow_table.created_at else None,
        "updated_at": workflow_table.updated_at.isoformat() if workflow_table.updated_at else None,
        "running": getattr(workflow_table, 'running', False)
    }

