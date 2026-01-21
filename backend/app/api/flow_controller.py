"""
流程控制器

提供流程的 CRUD 操作接口
"""
from typing import Optional

from fastapi import APIRouter, HTTPException

from uuid import uuid4
from app.service.domain.flow import FlowRecord
from app.service.domain.flow_draft import FlowDraft
from app.service.storage.mysql.mapping.workflow_mapping import map_to_workflow_record
from app.service.storage.mysql.service.workflow_service import WorkflowService
from app.service.util.date import now_local
from app.utils.log_util import get_logger
from app.utils.response_util import ResponseUtil

logger = get_logger(__name__)

flowController = APIRouter(
    prefix="/flow",
    tags=["flow"]
)


async def _record_exists(id: str) -> Optional[FlowRecord]:
    """检查流程记录是否存在"""
    ws = WorkflowService()
    record = await ws.load_by_id(id)
    return record.map_to_object(map_to_workflow_record)


@flowController.post("/flow/metadata")
async def upsert_flow_details(flow_data: FlowDraft):
    """
    创建或更新工作流（支持完整画布数据）
    
    - 如果流程不存在，则创建新流程（如果未提供id，则自动生成UUID）
    - 如果流程已存在，则更新流程数据
    - 支持传入 draft 字段保存画布数据
    """
    ws = WorkflowService()
    
    # 如果未提供id，自动生成UUID
    if not flow_data.id:
        flow_data.id = str(uuid4())
    
    flow_record = await _record_exists(flow_data.id)
    
    if flow_record is None:
        # 创建新记录
        # 类型由开始节点决定，如果画布为空则类型为空
        flow_type = None
        if flow_data.draft and isinstance(flow_data.draft, dict):
            # 从draft中提取类型（由开始节点决定）
            flow_type = flow_data.draft.get('type')
        elif flow_data.type:
            # 如果draft为空但传了type，使用传入的type
            flow_type = flow_data.type
        
        flow_record = FlowRecord(
            id=flow_data.id,
            name=flow_data.name,
            description=flow_data.description,
            tags=flow_data.tags,
            type=flow_type,  # 类型由开始节点决定，空画布时为空
            status='draft',
            created_at=now_local()
        )
        
        # 如果传入了 draft，使用传入的；否则初始化空 draft
        if flow_data.draft:
            flow_record.draft = flow_data.draft
            # 确保 draft 中有 id
            if isinstance(flow_record.draft, dict):
                flow_record.draft['id'] = flow_data.id
        else:
            # 初始化空的画布数据（不包含type）
            flow_record.draft = {
                "id": flow_data.id,
                "name": flow_data.name,
                "description": flow_data.description,
                "graphData": {"nodes": [], "edges": []}
            }

        await ws.insert(flow_record)
        logger.info(f"Created new flow: {flow_data.id}")
        return ResponseUtil.success(
            msg="创建成功",
            data={"id": flow_data.id, "message": "创建成功"}
        )
    
    else:
        # 更新现有记录
        # 类型由开始节点决定，如果传入了draft，从draft中提取类型
        flow_type = None
        if flow_data.draft and isinstance(flow_data.draft, dict):
            # 从draft中提取类型（由开始节点决定）
            flow_type = flow_data.draft.get('type')
        elif flow_data.type:
            # 如果draft为空但传了type，使用传入的type
            flow_type = flow_data.type
        
        update_data = {
            "name": flow_data.name,
            "description": flow_data.description,
            "tags": ",".join(flow_data.tags) if flow_data.tags else None,
            "updated_at": now_local()
        }
        
        # 如果有类型，更新类型
        if flow_type is not None:
            update_data["type"] = flow_type
        
        # 如果传入了 draft，更新 draft
        if flow_data.draft:
            update_data["draft"] = flow_data.draft
        else:
            # 仅更新 draft 中的元数据字段
            if isinstance(flow_record.draft, dict):
                flow_record.draft['name'] = flow_data.name
                flow_record.draft['description'] = flow_data.description
                # 不更新type，type由开始节点决定
                update_data["draft"] = flow_record.draft

        await ws.update_by_id(flow_data.id, new_data=update_data)
        logger.info(f"Updated flow: {flow_data.id}")
        return ResponseUtil.success(
            msg="更新成功",
            data={"id": flow_data.id, "message": "更新成功"}
        )


@flowController.get("/{flow_id}")
async def get_flow_detail(flow_id: str):
    """
    获取流程详情
    
    返回完整的流程数据，包括画布数据
    """
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    data = {
        "id": flow_record.id,
        "name": flow_record.name,
        "description": flow_record.description,
        "type": flow_record.type,
        "tags": flow_record.tags,
        "status": flow_record.status,
        "draft": flow_record.draft,
        "lock": flow_record.lock,
        "created_at": flow_record.created_at.isoformat() if flow_record.created_at else None,
        "created_by": flow_record.created_by,
        "updated_at": flow_record.updated_at.isoformat() if flow_record.updated_at else None,
        "updated_by": flow_record.updated_by,
        "published_at": flow_record.published_at.isoformat() if flow_record.published_at else None
    }
    
    return ResponseUtil.success(msg="查询成功", data=data)


@flowController.post("/{flow_id}/publish")
async def publish_flow(flow_id: str):
    """
    发布流程
    
    发布前会进行验证：
    - 检查是否有入口节点
    - 检查入口节点是否已配置
    """
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    if flow_record.status == 'published':
        raise HTTPException(status_code=400, detail="流程已发布")
    
    # 验证画布数据
    draft = flow_record.draft or {}
    graph_data = draft.get("graphData", {})
    nodes = graph_data.get("nodes", [])
    
    if not nodes:
        raise HTTPException(status_code=400, detail="画布为空，请先添加节点")
    
    # 检查是否有入口节点
    entry_node = next((n for n in nodes if n.get("type") == "entry-settings"), None)
    if not entry_node:
        raise HTTPException(status_code=400, detail="缺少进入设置节点")
    
    # 检查入口节点是否已配置
    if not entry_node.get("properties", {}).get("configured"):
        raise HTTPException(status_code=400, detail="进入设置节点未配置")
    
    # 更新状态为已发布
    await ws.update_by_id(flow_id, new_data={
        "status": "published",
        "published_at": now_local(),
        "updated_at": now_local()
    })
    
    logger.info(f"Published flow: {flow_id}")
    return ResponseUtil.success(
        msg="发布成功",
        data={"id": flow_id, "status": "published", "message": "发布成功"}
    )


@flowController.delete("/{flow_id}")
async def delete_flow(flow_id: str):
    """
    删除流程
    
    注意：已发布的流程不能删除，需要先归档
    """
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    if flow_record.status == 'published':
        raise HTTPException(status_code=400, detail="已发布的流程不能删除，请先归档")
    
    await ws.delete_by_id(flow_id)
    logger.info(f"Deleted flow: {flow_id}")
    return ResponseUtil.success(
        msg="删除成功",
        data={"id": flow_id, "message": "删除成功"}
    )


@flowController.post("/{flow_id}/archive")
async def archive_flow(flow_id: str):
    """
    归档流程
    
    将已发布的流程归档，归档后可以删除
    """
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    if flow_record.status == 'archived':
        raise HTTPException(status_code=400, detail="流程已归档")
    
    await ws.update_by_id(flow_id, new_data={
        "status": "archived",
        "updated_at": now_local()
    })
    
    logger.info(f"Archived flow: {flow_id}")
    return ResponseUtil.success(
        msg="归档成功",
        data={"id": flow_id, "status": "archived", "message": "归档成功"}
    )
