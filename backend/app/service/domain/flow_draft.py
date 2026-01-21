"""流程画布数据模型

用于接收前端传递的完整画布数据（包含 graphData）
"""
from typing import List, Optional

from app.service.domain.named_entity import NamedEntityInContext


class FlowDraft(NamedEntityInContext):
    """流程画布数据请求模型
    
    用于创建/更新流程时携带完整的画布数据
    - 创建时 id 可选，后端会自动生成 UUID
    - 更新时必须提供 id
    """
    id: Optional[str] = None  # 创建时可选，更新时必填
    description: Optional[str] = None
    tags: Optional[List[str]] = ["General"]
    type: Optional[str] = 'schedule_once'  # 创建时可选，类型由开始节点决定
    draft: Optional[dict] = None  # 画布数据 { graphData: { nodes: [], edges: [] } }

