# Bastion 营销自动化后端技术方案

## 1. 现状分析

### 1.1 参考 Tracardi 架构

通过分析 tracardi 源码，其数据模型设计如下：

```
FlowMetaData (API请求模型)     FlowRecord (数据库记录)        Flow (执行模型)
├── id                         ├── id                        ├── id
├── name                       ├── name                      ├── name
├── description                ├── description               ├── description
├── tags                       ├── tags                      ├── tags
└── type                       ├── type                      ├── type
                               ├── draft: dict  ←────────────├── flowGraph
                               ├── timestamp                 ├── timestamp
                               ├── deploy_timestamp          └── ...
                               └── ...

                               Flow.from_workflow_record(record)
                               将 record.draft 反序列化为 Flow 对象
```

**关键发现**：
- `FlowMetaData` 只包含基础元数据（不含 draft）
- `FlowRecord.draft` 存储完整画布 JSON
- 创建时，controller 自动初始化 `draft` 字段
- 需要扩展接口来支持保存完整画布数据

### 1.2 现有 API 接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/v1/flows/entity` | 获取工作流列表 |
| POST | `/api/v1/flow/flow/metadata` | 创建/更新工作流元数据 |

### 1.3 现有数据库表

```sql
CREATE TABLE `workflow` (
  `id` varchar(40) NOT NULL,
  `timestamp` datetime DEFAULT NULL,
  `deploy_timestamp` datetime DEFAULT NULL,
  `name` varchar(64) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `type` varchar(64) DEFAULT NULL,
  `tags` varchar(255) DEFAULT NULL,
  `draft` json DEFAULT NULL,
  ...
);
```

---

## 2. 表结构优化

### 2.1 字段变更

| 变更类型 | 原字段 | 新字段 | 说明 |
|---------|-------|--------|------|
| 🔄 重命名 | `timestamp` | `created_at` | 语义更清晰 |
| 🔄 重命名 | `deploy_timestamp` | `published_at` | 语义更清晰 |
| 🔄 重命名 | `deployed` | `status` | 支持多状态 |
| ➕ 新增 | - | `created_by` | 创建人 |
| ➕ 新增 | - | `updated_at` | 更新时间 |
| ➕ 新增 | - | `updated_by` | 更新人 |
| ❌ 删除 | `file_name` | - | 不需要 |
| ❌ 删除 | `debug_enabled` | - | 不需要 |
| ❌ 删除 | `debug_logging_level` | - | 不需要 |

### 2.2 优化后的表结构

```sql
DROP TABLE IF EXISTS `workflow`;
CREATE TABLE `workflow` (
  `id` varchar(40) NOT NULL COMMENT '流程ID',
  `name` varchar(64) DEFAULT NULL COMMENT '流程名称',
  `description` varchar(255) DEFAULT NULL COMMENT '流程描述',
  `type` varchar(64) NOT NULL DEFAULT 'schedule_once' COMMENT '流程类型',
  `tags` varchar(255) DEFAULT NULL COMMENT '标签',
  `draft` json DEFAULT NULL COMMENT '画布数据JSON',
  `status` varchar(20) NOT NULL DEFAULT 'draft' COMMENT '状态',
  `lock` tinyint(1) DEFAULT 0 COMMENT '是否锁定',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `created_by` varchar(64) DEFAULT NULL COMMENT '创建人',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `updated_by` varchar(64) DEFAULT NULL COMMENT '更新人',
  `published_at` datetime DEFAULT NULL COMMENT '发布时间',
  PRIMARY KEY (`id`),
  KEY `ix_workflow_type` (`type`),
  KEY `ix_workflow_name` (`name`),
  KEY `ix_workflow_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='营销流程表';
```

---

## 3. API 接口设计

### 3.1 接口清单

| 方法 | 路径 | 描述 | 状态 |
|------|------|------|------|
| GET | `/api/v1/flows/entity` | 获取工作流列表 | ✅ 已实现 |
| POST | `/api/v1/flow/flow/metadata` | 创建/更新工作流（支持完整画布数据） | 🔄 需扩展 |
| GET | `/api/v1/flow/{id}` | 获取流程详情 | ❌ 待实现 |
| POST | `/api/v1/flow/{id}/publish` | 发布流程 | ❌ 待实现 |
| DELETE | `/api/v1/flow/{id}` | 删除流程 | ❌ 待实现 |
| GET | `/api/v1/sms/channels` | 获取短信通道列表（Mock） | ❌ 待实现 |
| POST | `/api/v1/sms/test` | 测试发送短信（控制台打印） | ❌ 待实现 |

### 3.2 数据模型扩展

参考 tracardi 模式，创建新的请求模型来接收完整画布数据：

```python
# flow_metadata.py - 保持不变，用于基础元数据
class FlowMetaData(NamedEntityInContext):
    description: str
    tags: Optional[List[str]] = ["General"]
    type: str = 'collection'


# flow_draft.py - 新增，用于保存完整画布
class FlowDraft(NamedEntityInContext):
    description: Optional[str] = None
    tags: Optional[List[str]] = ["General"]
    type: str = 'schedule_once'
    draft: Optional[dict] = None  # 画布数据（包含 graphData）
```

### 3.3 接口实现

#### 3.3.1 创建/更新工作流（扩展）

```python
# flow_controller.py

from app.service.domain.flow_draft import FlowDraft

@flowController.post("/flow/metadata")
async def upsert_flow_details(flow_data: FlowDraft):
    """
    创建或更新工作流（支持完整画布数据）
    """
    ws = WorkflowService()
    flow_record = await _record_exists(flow_data.id)
    
    if flow_record is None:
        # 创建新记录
        flow_record = FlowRecord(**flow_data.model_dump(exclude={'draft'}))
        flow_record.created_at = now_local()
        
        # 如果传入了 draft，使用传入的；否则初始化空 draft
        if flow_data.draft:
            flow_record.draft = flow_data.draft
        else:
            flow_record.draft = {
                "graphData": {"nodes": [], "edges": []}
            }
        
        return await ws.insert(flow_record)
    
    else:
        # 更新现有记录
        update_data = {
            "name": flow_data.name,
            "description": flow_data.description,
            "tags": ",".join(flow_data.tags) if flow_data.tags else None,
            "type": flow_data.type,
            "updated_at": now_local()
        }
        
        # 如果传入了 draft，更新 draft
        if flow_data.draft:
            update_data["draft"] = flow_data.draft
        
        return await ws.update_by_id(flow_data.id, new_data=update_data)
```

#### 3.3.2 获取流程详情

```python
@flowController.get("/{flow_id}")
async def get_flow_detail(flow_id: str):
    """获取流程详情"""
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="Flow not found")
    
    return {
        "id": flow_record.id,
        "name": flow_record.name,
        "description": flow_record.description,
        "type": flow_record.type,
        "tags": flow_record.tags,
        "status": flow_record.status,
        "draft": flow_record.draft,
        "created_at": flow_record.created_at,
        "updated_at": flow_record.updated_at,
        "published_at": flow_record.published_at
    }
```

#### 3.3.3 发布流程

```python
@flowController.post("/{flow_id}/publish")
async def publish_flow(flow_id: str):
    """发布流程"""
    ws = WorkflowService()
    record = await ws.load_by_id(flow_id)
    flow_record = record.map_to_object(map_to_workflow_record)
    
    if flow_record is None:
        raise HTTPException(status_code=404, detail="Flow not found")
    
    # 验证画布数据
    draft = flow_record.draft or {}
    graph_data = draft.get("graphData", {})
    nodes = graph_data.get("nodes", [])
    
    # 检查是否有入口节点
    entry_node = next((n for n in nodes if n.get("type") == "entry-settings"), None)
    if not entry_node:
        raise HTTPException(status_code=400, detail="缺少进入设置节点")
    
    # 检查入口节点是否已配置
    if not entry_node.get("properties", {}).get("configured"):
        raise HTTPException(status_code=400, detail="进入设置节点未配置")
    
    # 验证 DAG（无环检测）
    if not validate_dag(graph_data):
        raise HTTPException(status_code=400, detail="流程存在循环依赖")
    
    # 更新状态
    await ws.update_by_id(flow_id, new_data={
        "status": "published",
        "published_at": now_local()
    })
    
    return {"id": flow_id, "status": "published", "message": "发布成功"}
```

#### 3.3.4 删除流程

```python
@flowController.delete("/{flow_id}")
async def delete_flow(flow_id: str):
    """删除流程"""
    ws = WorkflowService()
    await ws.delete_by_id(flow_id)
    return {"message": "删除成功"}
```

#### 3.3.5 测试发送短信（控制台打印）

```python
# sms_controller.py

from pydantic import BaseModel
from app.utils.log_util import get_logger

logger = get_logger(__name__)

class SmsTestRequest(BaseModel):
    phone: str
    content: str
    channel: str = "aliyun"

@smsController.post("/test")
async def test_send_sms(request: SmsTestRequest):
    """测试发送短信（只打印到控制台）"""
    logger.info(f"[SMS TEST] 通道: {request.channel}")
    logger.info(f"[SMS TEST] 手机号: {request.phone}")
    logger.info(f"[SMS TEST] 内容: {request.content}")
    
    # 控制台打印
    print(f"\n{'='*50}")
    print(f"📱 短信测试发送")
    print(f"{'='*50}")
    print(f"通道: {request.channel}")
    print(f"手机号: {request.phone}")
    print(f"内容: {request.content}")
    print(f"{'='*50}\n")
    
    return {"success": True, "message": "测试短信已发送（控制台）"}

@smsController.get("/channels")
async def get_sms_channels():
    """获取短信通道列表（Mock数据）"""
    return {
        "channels": [
            {"id": "aliyun", "name": "阿里云短信", "provider": "aliyun"},
            {"id": "tencent", "name": "腾讯云短信", "provider": "tencent"},
            {"id": "mengwang", "name": "梦网云短信", "provider": "mengwang"}
        ]
    }
```

---

## 4. DAG 转换与执行（参考 Tracardi）

### 4.1 架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                     前端画布 JSON                                │
│  { graphData: { nodes: [...], edges: [...] } }                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FlowGraphConverter                              │
│  将前端 JSON 转换为内部 DagGraph 结构                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     DagProcessor                                 │
│  - 验证 DAG（无环检测）                                          │
│  - 找到起始节点（entry-settings）                                │
│  - 拓扑排序（DagGraphSorter）                                    │
│  - 生成执行图（GraphInvoker）                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     GraphInvoker                                 │
│  按拓扑顺序执行各节点                                            │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
       ┌──────────┐    ┌──────────┐    ┌──────────┐
       │ 进入设置  │    │ 延时设置  │    │ 短信通知  │
       │ Executor │    │ Executor │    │ Executor │
       └──────────┘    └──────────┘    └──────────┘
```

### 4.2 核心实现（简化版）

```python
# service/wf/dag_processor.py

from collections import defaultdict
from typing import List, Dict, Any

class DagNode:
    """DAG 节点"""
    def __init__(self, id: str, type: str, properties: dict):
        self.id = id
        self.type = type
        self.properties = properties
        self.next_nodes: List[str] = []

class DagGraph:
    """DAG 图"""
    def __init__(self):
        self.nodes: Dict[str, DagNode] = {}
        self.entry_node_id: str = None
    
    @classmethod
    def from_graph_data(cls, graph_data: dict) -> 'DagGraph':
        """从前端 JSON 构建 DAG（参考 FlowGraphConverter）"""
        dag = cls()
        
        # 构建节点
        for node in graph_data.get('nodes', []):
            dag_node = DagNode(
                id=node['id'],
                type=node['type'],
                properties=node.get('properties', {})
            )
            dag.nodes[node['id']] = dag_node
            
            if node['type'] == 'entry-settings':
                dag.entry_node_id = node['id']
        
        # 构建边
        for edge in graph_data.get('edges', []):
            source_id = edge.get('sourceNodeId') or edge.get('source')
            target_id = edge.get('targetNodeId') or edge.get('target')
            if source_id in dag.nodes:
                dag.nodes[source_id].next_nodes.append(target_id)
        
        return dag
    
    def validate(self) -> bool:
        """验证 DAG（无环检测）- 参考 DagProcessor"""
        visited = set()
        rec_stack = set()
        
        def has_cycle(node_id: str) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            
            node = self.nodes.get(node_id)
            if node:
                for next_id in node.next_nodes:
                    if next_id not in visited:
                        if has_cycle(next_id):
                            return True
                    elif next_id in rec_stack:
                        return True
            
            rec_stack.remove(node_id)
            return False
        
        for node_id in self.nodes:
            if node_id not in visited:
                if has_cycle(node_id):
                    return False
        return True
    
    def topological_sort(self) -> List[str]:
        """拓扑排序（参考 DagGraphSorter）"""
        if not self.entry_node_id:
            return []
        
        visited = set()
        stack = []
        
        def dfs(node_id: str):
            visited.add(node_id)
            node = self.nodes.get(node_id)
            if node:
                for next_id in node.next_nodes:
                    if next_id not in visited:
                        dfs(next_id)
            stack.insert(0, node_id)
        
        dfs(self.entry_node_id)
        return stack[::-1]  # 反转得到正确顺序


def validate_dag(graph_data: dict) -> bool:
    """验证画布数据是否为合法 DAG"""
    dag = DagGraph.from_graph_data(graph_data)
    return dag.validate()
```

### 4.3 节点执行器

```python
# service/wf/executors.py

from typing import List
from app.utils.log_util import get_logger

logger = get_logger(__name__)

# 节点执行器注册表
NODE_EXECUTORS = {}

def register_executor(node_type: str):
    """注册节点执行器"""
    def decorator(func):
        NODE_EXECUTORS[node_type] = func
        return func
    return decorator


@register_executor('entry-settings')
def execute_entry_node(user_ids: List[str], properties: dict) -> List[str]:
    """进入设置节点：筛选符合条件的用户"""
    entry_condition = properties.get('entryCondition', {})
    audience = properties.get('audience', {})
    
    logger.info(f"[ENTRY] 进入流程用户数: {len(user_ids)}")
    logger.info(f"[ENTRY] 流程类型: {entry_condition.get('flowType')}")
    
    # TODO: 根据 audience 配置筛选用户
    return user_ids


@register_executor('delay-settings')
def execute_delay_node(user_ids: List[str], properties: dict) -> List[str]:
    """延时设置节点"""
    action_type = properties.get('actionType', 'delay')
    
    if action_type == 'no_send':
        logger.info(f"[DELAY] 不发送，跳过 {len(user_ids)} 用户")
        return []
    
    if action_type == 'immediate':
        logger.info(f"[DELAY] 立即执行")
        return user_ids
    
    delay_value = properties.get('delayValue', 15)
    delay_unit = properties.get('delayUnit', 'minute')
    logger.info(f"[DELAY] 延时 {delay_value} {delay_unit}")
    
    # 实际使用 Celery 时：apply_async(countdown=seconds)
    return user_ids


@register_executor('sms-notification')
def execute_sms_node(user_ids: List[str], properties: dict) -> List[str]:
    """短信通知节点（控制台打印）"""
    channel = properties.get('channel', 'aliyun')
    content_parts = properties.get('contentParts', [])
    
    # 构建短信内容
    content = ''
    for part in content_parts:
        if part.get('type') == 'text':
            content += part.get('value', '')
        elif part.get('type') == 'property':
            content += f"@{part.get('defaultValue', '')}"
    
    # 打印到控制台
    for user_id in user_ids:
        print(f"[SMS] 通道: {channel}, 用户: {user_id}, 内容: {content}")
        logger.info(f"[SMS] 通道: {channel}, 用户: {user_id}, 内容: {content}")
    
    return user_ids
```

### 4.4 流程执行器

```python
# service/wf/workflow.py（参考 tracardi WorkFlow）

from typing import List
from .dag_processor import DagGraph
from .executors import NODE_EXECUTORS
from app.utils.log_util import get_logger

logger = get_logger(__name__)


class WorkFlowExecutor:
    """流程执行器（参考 tracardi WorkFlow）"""
    
    def __init__(self, graph_data: dict, user_ids: List[str]):
        self.dag = DagGraph.from_graph_data(graph_data)
        self.user_ids = user_ids
    
    def execute(self) -> dict:
        """执行流程"""
        # 1. 验证 DAG
        if not self.dag.validate():
            raise ValueError("流程存在循环依赖")
        
        # 2. 拓扑排序
        execution_order = self.dag.topological_sort()
        logger.info(f"[WORKFLOW] 执行顺序: {execution_order}")
        
        # 3. 按顺序执行节点
        current_users = self.user_ids
        results = []
        
        for node_id in execution_order:
            node = self.dag.nodes.get(node_id)
            if not node:
                continue
            
            executor = NODE_EXECUTORS.get(node.type)
            if executor:
                logger.info(f"[WORKFLOW] 执行节点: {node_id} ({node.type})")
                current_users = executor(current_users, node.properties)
                results.append({
                    "node_id": node_id,
                    "node_type": node.type,
                    "user_count": len(current_users)
                })
                
                if not current_users:
                    logger.info(f"[WORKFLOW] 无用户继续，流程结束")
                    break
        
        logger.info(f"[WORKFLOW] 流程执行完成")
        return {
            "total_users": len(self.user_ids),
            "final_users": len(current_users),
            "results": results
        }
```

---

## 5. 前端接口适配

```javascript
// frontend/src/api/flow.js

// 获取工作流列表 - 不变
export function getFlowList() {
  return request({ url: '/flows/entity', method: 'get' })
}

// 创建/更新工作流（保存草稿）
export function saveFlow(data) {
  // data: { id, name, description, type, tags, draft: { graphData: {...} } }
  return request({ url: '/flow/flow/metadata', method: 'post', data })
}

// 获取工作流详情
export function getFlowDetail(id) {
  return request({ url: `/flow/${id}`, method: 'get' })
}

// 发布工作流
export function publishFlow(id) {
  return request({ url: `/flow/${id}/publish`, method: 'post' })
}

// 删除工作流
export function deleteFlow(id) {
  return request({ url: `/flow/${id}`, method: 'delete' })
}

// 测试发送短信
export function testSendSms(data) {
  return request({ url: '/sms/test', method: 'post', data })
}

// 获取短信通道列表
export function getSmsChannels() {
  return request({ url: '/sms/channels', method: 'get' })
}
```

---

## 6. 实现计划

### 6.1 第一阶段：核心 CRUD（3天）

| 任务 | 时间 |
|------|------|
| 更新 workflow 表结构和 Schema | 0.5天 |
| 创建 FlowDraft 模型，扩展 POST /flow/flow/metadata | 0.5天 |
| 实现 GET /flow/{id} 详情接口 | 0.5天 |
| 实现 POST /flow/{id}/publish 发布接口 | 0.5天 |
| 实现 DELETE /flow/{id} 删除接口 | 0.5天 |
| 前端接口适配 + 联调 | 0.5天 |

### 6.2 第二阶段：执行引擎（4天）

| 任务 | 时间 |
|------|------|
| 实现 DagGraph、DagNode（参考 tracardi） | 1天 |
| 实现 DAG 验证和拓扑排序 | 1天 |
| 实现节点执行器（entry/delay/sms） | 1天 |
| 短信打印到控制台 + 测试 | 1天 |

### 6.3 第三阶段：辅助功能（1天）

| 任务 | 时间 |
|------|------|
| GET /sms/channels（Mock数据） | 0.5天 |
| POST /sms/test（控制台打印） | 0.5天 |

---

## 7. 总结

### 7.1 与 Tracardi 对比

| 项目 | Tracardi | Bastion |
|------|----------|---------|
| API 请求模型 | FlowMetaData（不含 draft） | FlowDraft（含 draft） |
| 数据库模型 | FlowRecord（含 draft） | 同 |
| DAG 转换 | FlowGraphConverter | DagGraph.from_graph_data |
| DAG 处理 | DagProcessor | 简化版 DagGraph |
| 拓扑排序 | DagGraphSorter | 内置 topological_sort |
| 执行器 | GraphInvoker | WorkFlowExecutor |

### 7.2 需要新增的接口（3个）

| 接口 | 说明 |
|------|------|
| `GET /api/v1/flow/{id}` | 获取详情 |
| `POST /api/v1/flow/{id}/publish` | 发布 |
| `DELETE /api/v1/flow/{id}` | 删除 |

### 7.3 需要扩展的接口（1个）

| 接口 | 说明 |
|------|------|
| `POST /api/v1/flow/flow/metadata` | 扩展支持 draft 字段 |

### 7.4 短信发送策略

| 阶段 | 实现 |
|------|------|
| **第一阶段** | `print()` + `logger.info()` 打印到控制台 |
| 第二阶段 | 对接第三方 SDK |

### 7.5 总工期

| 阶段 | 工期 |
|------|------|
| 核心 CRUD | 3天 |
| 执行引擎 | 4天 |
| 辅助功能 | 1天 |
| **总计** | **8天** |
