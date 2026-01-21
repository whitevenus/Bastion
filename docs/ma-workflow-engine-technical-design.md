# MA营销自动化平台 - 流程画布引擎技术方案文档

> **文档版本**: v1.0
> **创建日期**: 2026-01-21
> **文档类型**: 技术架构设计文档

---

## 目录

1. [项目背景与目标](#1-项目背景与目标)
2. [现状分析](#2-现状分析)
3. [技术选型](#3-技术选型)
4. [核心架构设计](#4-核心架构设计)
5. [数据模型设计](#5-数据模型设计)
6. [流程引擎实现](#6-流程引擎实现)
7. [触发机制设计](#7-触发机制设计)
8. [执行引擎实现](#8-执行引擎实现)
9. [节点系统设计](#9-节点系统设计)
10. [状态管理与上下文传递](#10-状态管理与上下文传递)
11. [错误处理与重试机制](#11-错误处理与重试机制)
12. [性能优化与扩展性](#12-性能优化与扩展性)
13. [监控与可观测性](#13-监控与可观测性)
14. [安全与权限控制](#14-安全与权限控制)
15. [实施路径](#15-实施路径)

---

## 1. 项目背景与目标

### 1.1 项目背景

Bastion是一个营销自动化平台（Marketing Automation, MA），旨在帮助企业自动化营销流程，实现精准的客户触达和转化。平台的核心功能是通过可视化流程画布设计营销工作流，并自动执行这些工作流。

当前项目已具备：
- ✅ 完整的Vue 3 + LogicFlow可视化画布设计器
- ✅ MySQL数据库存储工作流定义
- ✅ 3种基础节点类型（进入设置、延时设置、短信通知）
- ✅ 工作流的增删改查和发布/归档流程

**缺失的核心功能**：
- ❌ 工作流执行引擎
- ❌ 触发机制（定时触发、事件触发）
- ❌ 节点执行逻辑
- ❌ 工作流实例管理
- ❌ 执行日志和监控

### 1.2 项目目标

构建一个完整、可扩展、高性能的营销自动化工作流引擎，实现：

1. **可视化设计 → 可执行流程**：将LogicFlow画布的JSON数据转换为DAG（有向无环图）并执行
2. **多种触发方式**：支持定时触发、事件触发、条件触发
3. **灵活的节点系统**：可插拔的节点架构，支持自定义节点开发
4. **强大的执行能力**：异步执行、并行处理、状态管理、上下文传递
5. **完善的管理能力**：实例追踪、执行日志、错误处理、重试机制
6. **高性能与可扩展性**：支持大规模工作流执行，横向扩展

---

## 2. 现状分析

### 2.1 当前架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                         前端层 (Vue 3)                          │
├─────────────────────────────────────────────────────────────────────┤
│  FlowDesigner.vue          LogicFlow画布编辑器                │
│  FlowList.vue              工作流列表                          │
│  logicflow-nodes.js        自定义节点注册                      │
└─────────────────────┬─────────────────────────────────────────────┘
                      │ HTTP/REST API
                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        后端层 (FastAPI)                        │
├─────────────────────────────────────────────────────────────────────┤
│  flow_controller.py         工作流CRUD + 发布/归档         │
│  workflow_service.py       数据库操作                          │
│  FlowRecord               工作流领域模型                       │
└─────────────────────┬─────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      数据存储层 (MySQL)                          │
├─────────────────────────────────────────────────────────────────────┤
│  workflow table            存储工作流定义                     │
│  - draft (JSON)         LogicFlow画布数据                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 现有数据结构

#### workflow表结构

```python
class WorkflowTable(Base):
    id: str                    # UUID主键
    name: str                  # 工作流名称
    description: str            # 描述
    type: str                  # 工作流类型（由入口节点决定）
    tags: str                  # 标签（逗号分隔）
    draft: dict                # JSON格式画布数据
    status: str                # draft/published/archived
    lock: bool                # 是否锁定
    created_at: datetime
    updated_at: datetime
    published_at: datetime
    created_by: str
    updated_by: str
    running: bool             # 运行时标志
```

#### draft字段JSON结构

```json
{
  "id": "workflow-uuid",
  "name": "工作流名称",
  "type": "schedule_once",
  "graphData": {
    "nodes": [
      {
        "id": "node-id",
        "type": "entry-settings|delay-settings|sms-notification",
        "x": 100,
        "y": 100,
        "properties": {
          "configured": true,
          "flowType": "schedule_once",
          "entryCondition": { ... },
          "audience": { ... },
          "actionType": "delay",
          "delayValue": 15,
          "delayUnit": "minute",
          "channel": "aliyun",
          "content": "消息内容"
        }
      }
    ],
    "edges": [
      {
        "id": "edge-id",
        "source": "node1-id",
        "target": "node2-id",
        "type": "polyline"
      }
    ]
  }
}
```

### 2.3 现有节点类型

| 节点类型 | 用途 | 连接点 | properties字段 |
|---------|------|---------|---------------|
| entry-settings | 进入设置（触发器配置） | 仅输出 | flowType, entryCondition, audience |
| delay-settings | 延时设置 | 输入+输出 | actionType, delayValue, delayUnit |
| sms-notification | 短信通知 | 输入+输出 | channel, configType, content |

### 2.4 参考项目：Tracardi工作流引擎

通过分析Tracardi的开源实现，其核心架构包括：

#### 核心组件

1. **GraphInvoker** (`graph_invoker.py`)
   - 核心执行引擎
   - 负责节点实例化、执行、结果收集
   - 支持异步执行（asyncio）
   - 管理节点间的数据流

2. **WorkFlow** (`work_flow.py`)
   - 将画布定义转换为执行DAG
   - 管理工作流生命周期
   - 处理循环依赖检测

3. **WorkflowManagerAsync** (`workflow_manager_async.py`)
   - 管理工作流触发
   - 处理事件路由规则
   - 支持profile和session管理

#### 执行流程

```
Event Input
    ↓
WorkflowManagerAsync.trigger_workflows_for_events()
    ↓
Rules Engine（匹配触发规则）
    ↓
WorkFlow.invoke()
    ↓
GraphInvoker.init()（初始化所有节点）
    ↓
GraphInvoker.run()（按DAG顺序执行节点）
    ↓
Node Execution（逐个节点执行）
    ↓
Result Collection（收集输出）
    ↓
Edge Propagation（传递给下游节点）
```

---

## 3. 技术选型

### 3.1 核心技术栈

| 组件 | 技术选型 | 理由 |
|-------|----------|------|
| **前端画布** | LogicFlow (已使用) | 轻量级、易扩展、支持自定义节点 |
| **后端框架** | FastAPI (已使用) | 高性能、原生异步、自动API文档 |
| **数据库** | MySQL (已使用) | 成熟稳定、支持JSON存储 |
| **执行引擎** | Python asyncio | 原生异步支持、适合IO密集型任务 |
| **定时任务** | APScheduler | 轻量级、支持cron、与FastAPI集成好 |
| **事件总线** | Redis Pub/Sub | 高性能、支持发布订阅模式 |
| **任务队列** | Celery + Redis | 分布式任务队列、支持异步执行、重试机制 |
| **状态存储** | Redis | 内存级缓存、支持过期、支持分布式锁 |

### 3.2 执行引擎选型对比

#### 方案A：使用Tracardi引擎

**优点**：
- 开箱即用，已验证成熟
- 功能完善（支持条件分支、join节点等）
- 文档和代码可参考

**缺点**：
- 过于复杂，包含大量Bastion不需要的功能
- 学习曲线陡峭
- 定制化成本高
- 代码耦合度高

#### 方案B：自研轻量级引擎（推荐）

**优点**：
- 完全控制，按需实现
- 代码简洁，易于维护
- 可针对MA场景优化
- 学习成本低

**缺点**：
- 需要从零开发
- 需要考虑边界情况

**结论**：采用方案B - 自研轻量级引擎，参考Tracardi架构但不直接使用

### 3.3 工作流执行模式选择

#### 模式对比

| 执行模式 | 描述 | 优点 | 缺点 |
|---------|------|------|------|
| **同步执行** | 按DAG顺序逐节点执行，阻塞等待 | 简单易实现 | 性能差、并发能力弱 |
| **异步并行** | 可并行节点异步执行，await结果 | 高性能、高并发 | 需要处理并发问题 |
| **混合模式** | 有依赖顺序执行，无依赖并行执行 | 平衡性能与逻辑 | 实现复杂 |

**推荐**：异步并行执行
- 无依赖的节点可以并行执行
- 有依赖的节点按DAG顺序执行
- 使用asyncio并发执行

---

## 4. 核心架构设计

### 4.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         前端层 (Vue 3 + LogicFlow)                 │
└────────────────────────┬────────────────────────────────────────────────┘
                     │ HTTP API
                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       API Gateway (FastAPI)                        │
│  - 工作流CRUD接口                                                      │
│  - 手动触发接口                                                        │
│  - 实例查询接口                                                        │
└────────────────┬────────────────────────────────┬────────────────────┘
                 │                                │
                 ▼                                ▼
┌──────────────────────────┐      ┌──────────────────────────────┐
│   Workflow Manager      │      │  Workflow Scheduler        │
│  (工作流管理器)          │      │   (定时触发器)              │
│                         │      │                          │
│  - 加载工作流定义       │      │  - APScheduler            │
│  - 转换为执行DAG       │      │  - Cron表达式解析          │
│  - 管理实例生命周期     │      │  - 触发工作流            │
└───────────┬────────────┘      └──────────┬──────────────────────┘
            │                                │
            │      ┌───────────────────────┐ │
            └─────▶│  Message Queue        │◀┘
                    │  (Celery + Redis)    │
                    └───────────┬───────────┘
                                │
                ┌───────────────┴───────────────┐
                ▼                              ▼
┌──────────────────────────┐    ┌──────────────────────────────┐
│  Workflow Executor      │    │   Event Listener         │
│  (工作流执行器)          │    │   (事件触发器)              │
│                         │    │                          │
│  - DAG执行引擎          │    │  - Redis Pub/Sub监听      │
│  - 节点执行器          │    │  - 事件匹配              │
│  - 状态管理           │    │  - 触发工作流            │
└───────────┬────────────┘    └──────────┬──────────────────────┘
            │                             │
            ▼                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Node Executors (节点执行器)                      │
├─────────────────────────────────────────────────────────────────────┤
│  - DelayNodeExecutor        - 延时节点执行                       │
│  - SmsNodeExecutor          - 短信节点执行                       │
│  - ConditionNodeExecutor    - 条件节点执行                       │
│  - ActionNodeExecutor      - 动作节点执行                       │
│  - JoinNodeExecutor        - 汇聚节点执行                       │
└────────────────────────┬────────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
┌──────────────────┐    ┌──────────────────────┐
│  State Store     │    │  Execution Log       │
│  (Redis)        │    │  (MySQL)            │
│                 │    │                      │
│  - 执行状态       │    │  - 节点执行日志       │
│  - 上下文数据     │    │  - 错误日志           │
│  - 变量存储       │    │  - 执行指标           │
└──────────────────┘    └──────────────────────┘
```

### 4.2 核心组件职责

#### 4.2.1 Workflow Manager（工作流管理器）

**职责**：
- 从数据库加载已发布的工作流定义
- 将LogicFlow JSON转换为可执行的DAG
- 管理工作流实例的创建和生命周期
- 验证工作流的有效性（无循环、节点配置完整）

**核心方法**：
```python
class WorkflowManager:
    async def load_workflow(workflow_id: str) -> WorkflowDefinition
    async def validate_workflow(definition: WorkflowDefinition) -> ValidationResult
    async def convert_to_dag(graph_data: dict) -> ExecutionDAG
    async def create_instance(workflow_id: str, trigger_context: dict) -> WorkflowInstance
```

#### 4.2.2 Workflow Scheduler（定时触发器）

**职责**：
- 管理APScheduler定时任务
- 解析cron表达式
- 在指定时间触发工作流
- 管理触发任务的注册和取消

**支持的时间类型**：
- `schedule_once`: 一次性定时（指定时间戳）
- `schedule_repeat`: 重复定时（cron表达式）

#### 4.2.3 Event Listener（事件监听器）

**职责**：
- 监听Redis Pub/Sub事件总线
- 根据事件类型和属性匹配触发规则
- 创建工作流实例并触发执行

**支持的事件类型**：
- 用户事件：注册、登录、购买、浏览等
- 行为事件：点击、页面访问、表单提交等
- 系统事件：数据更新、时间到达等

#### 4.2.4 Workflow Executor（工作流执行器）

**职责**：
- 执行DAG工作流
- 管理节点执行顺序
- 处理节点间的数据传递
- 管理执行状态和错误处理

**核心算法**：拓扑排序 + 广度优先遍历

```python
class WorkflowExecutor:
    async def execute(
        self,
        instance: WorkflowInstance,
        context: ExecutionContext
    ) -> ExecutionResult

    async def _execute_dag_topologically(
        self,
        dag: ExecutionDAG,
        context: ExecutionContext
    ) -> None
```

#### 4.2.5 Node Executors（节点执行器）

**职责**：
- 实现各类节点的执行逻辑
- 处理节点输入参数
- 返回执行结果（Result对象）
- 处理节点错误和重试

**节点类型**：
1. **Trigger节点**：进入设置，定义触发条件
2. **Delay节点**：延时等待
3. **Action节点**：发送短信、推送、邮件等
4. **Condition节点**：条件分支
5. **Join节点**：多路汇聚

---

## 5. 数据模型设计

### 5.1 核心领域模型

#### WorkflowDefinition（工作流定义）

```python
@dataclass
class WorkflowDefinition:
    """工作流定义（从数据库draft字段解析）"""
    id: str                           # 工作流ID
    name: str                         # 工作流名称
    description: str                    # 描述
    type: WorkflowType                  # 工作流类型
    status: WorkflowStatus               # 状态
    nodes: List[WorkflowNode]           # 节点列表
    edges: List[WorkflowEdge]           # 边列表
    start_node_ids: List[str]           # 入口节点ID（无入边的节点）
    created_at: datetime
    updated_at: datetime

    def get_node(self, node_id: str) -> WorkflowNode:
        """根据ID获取节点"""
        ...

    def get_outgoing_edges(self, node_id: str) -> List[WorkflowEdge]:
        """获取节点出边"""
        ...

    def get_incoming_edges(self, node_id: str) -> List[WorkflowEdge]:
        """获取节点入边"""
        ...
```

#### WorkflowNode（工作流节点）

```python
@dataclass
class WorkflowNode:
    """工作流节点"""
    id: str                           # 节点ID
    type: str                          # 节点类型
    name: str                          # 节点名称
    x: int                            # 画布X坐标
    y: int                            # 画布Y坐标
    properties: dict                    # 节点配置属性
    inputs: List[str]                   # 输入端口列表
    outputs: List[str]                  # 输出端口列表

    # 执行时动态字段
    input_data: dict = field(default_factory=dict)  # 输入数据
    output_data: dict = field(default_factory=dict) # 输出数据
    execution_status: ExecutionStatus = None         # 执行状态
    execution_time: float = None                   # 执行耗时（秒）
    error: Exception = None                         # 错误信息
```

#### WorkflowEdge（工作流边）

```python
@dataclass
class WorkflowEdge:
    """工作流边（节点连接）"""
    id: str                           # 边ID
    source: str                        # 源节点ID
    target: str                        # 目标节点ID
    source_port: str                   # 源节点端口
    target_port: str                   # 目标节点端口
    type: str                          # 边类型

    # 执行时动态字段
    active: bool = False                # 是否激活（有数据流过）
    data: Any = None                    # 流经的数据
```

### 5.2 执行时数据模型

#### WorkflowInstance（工作流实例）

```python
@dataclass
class WorkflowInstance:
    """工作流执行实例"""
    id: str                           # 实例ID
    workflow_id: str                   # 关联的工作流ID
    trigger_type: TriggerType           # 触发类型
    trigger_context: dict              # 触发上下文
    status: InstanceStatus             # 实例状态
    started_at: datetime               # 开始时间
    completed_at: datetime = None      # 完成时间
    current_node_id: str = None       # 当前执行的节点
    context: ExecutionContext = None   # 执行上下文

    # 统计信息
    total_nodes: int = 0             # 总节点数
    executed_nodes: int = 0          # 已执行节点数
    failed_nodes: int = 0            # 失败节点数

    def to_dict(self) -> dict:
        """序列化为字典"""
        ...
```

#### ExecutionContext（执行上下文）

```python
@dataclass
class ExecutionContext:
    """工作流执行上下文"""
    instance_id: str                  # 实例ID
    workflow_id: str                  # 工作流ID
    profile_id: str = None           # 用户档案ID
    session_id: str = None           # 会话ID
    event_id: str = None             # 触发事件ID

    # 数据存储
    variables: dict = field(default_factory=dict)    # 变量存储
    node_results: dict = field(default_factory=dict)  # 节点执行结果
    shared_data: dict = field(default_factory=dict)   # 共享数据

    # 状态标志
    paused: bool = False            # 是否暂停
    stopped: bool = False           # 是否停止

    def set_variable(self, key: str, value: Any):
        """设置变量"""
        self.variables[key] = value

    def get_variable(self, key: str, default=None) -> Any:
        """获取变量"""
        return self.variables.get(key, default)

    def set_node_result(self, node_id: str, result: dict):
        """设置节点结果"""
        self.node_results[node_id] = result

    def get_node_result(self, node_id: str) -> dict:
        """获取节点结果"""
        return self.node_results.get(node_id)
```

#### ExecutionResult（执行结果）

```python
@dataclass
class ExecutionResult:
    """节点执行结果"""
    node_id: str                      # 节点ID
    success: bool                      # 是否成功
    output_port: str                   # 输出端口
    data: Any = None                   # 输出数据
    error: Exception = None             # 错误信息
    duration: float = 0               # 执行耗时（秒）
    metadata: dict = field(default_factory=dict)  # 元数据

    def to_dict(self) -> dict:
        """序列化为字典"""
        ...
```

### 5.3 数据库表设计扩展

#### workflow_instance表（工作流实例表）

```sql
CREATE TABLE workflow_instance (
    id VARCHAR(40) PRIMARY KEY COMMENT '实例ID (UUID)',
    workflow_id VARCHAR(40) NOT NULL COMMENT '工作流ID',
    workflow_name VARCHAR(64) COMMENT '工作流名称',
    trigger_type VARCHAR(20) NOT NULL COMMENT '触发类型: schedule/event/manual',

    -- 触发上下文
    trigger_context JSON COMMENT '触发上下文数据',
    profile_id VARCHAR(40) COMMENT '用户档案ID',
    session_id VARCHAR(40) COMMENT '会话ID',
    event_id VARCHAR(40) COMMENT '触发事件ID',

    -- 状态信息
    status VARCHAR(20) NOT NULL DEFAULT 'running' COMMENT '实例状态: running/completed/failed/paused/stopped',
    current_node_id VARCHAR(40) COMMENT '当前执行节点',

    -- 统计信息
    total_nodes INT DEFAULT 0 COMMENT '总节点数',
    executed_nodes INT DEFAULT 0 COMMENT '已执行节点数',
    failed_nodes INT DEFAULT 0 COMMENT '失败节点数',

    -- 时间信息
    started_at DATETIME NOT NULL COMMENT '开始时间',
    completed_at DATETIME COMMENT '完成时间',
    duration_ms BIGINT COMMENT '执行时长（毫秒）',

    -- 审计字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_workflow_id (workflow_id),
    INDEX idx_status (status),
    INDEX idx_started_at (started_at),
    FOREIGN KEY (workflow_id) REFERENCES workflow(id)
);
```

#### workflow_execution_log表（执行日志表）

```sql
CREATE TABLE workflow_execution_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    instance_id VARCHAR(40) NOT NULL COMMENT '实例ID',
    workflow_id VARCHAR(40) NOT NULL COMMENT '工作流ID',
    node_id VARCHAR(40) NOT NULL COMMENT '节点ID',
    node_type VARCHAR(50) COMMENT '节点类型',
    node_name VARCHAR(64) COMMENT '节点名称',

    -- 执行信息
    status VARCHAR(20) NOT NULL COMMENT '节点执行状态: success/failed/skipped',
    input_data JSON COMMENT '输入数据',
    output_data JSON COMMENT '输出数据',

    -- 错误信息
    error_message TEXT COMMENT '错误消息',
    error_trace TEXT COMMENT '错误堆栈',
    retry_count INT DEFAULT 0 COMMENT '重试次数',

    -- 性能信息
    duration_ms INT COMMENT '执行耗时（毫秒）',
    sequence_number INT COMMENT '执行序号',

    -- 时间信息
    started_at DATETIME COMMENT '节点开始时间',
    completed_at DATETIME COMMENT '节点完成时间',

    -- 审计字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_instance_id (instance_id),
    INDEX idx_workflow_id (workflow_id),
    INDEX idx_node_id (node_id),
    INDEX idx_started_at (started_at)
);
```

#### workflow_trigger表（触发规则表）

```sql
CREATE TABLE workflow_trigger (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    workflow_id VARCHAR(40) NOT NULL COMMENT '工作流ID',
    trigger_type VARCHAR(20) NOT NULL COMMENT '触发类型: schedule/event',

    -- 定时触发配置
    schedule_config JSON COMMENT '定时配置 (cron表达式、时间戳等)',

    -- 事件触发配置
    event_config JSON COMMENT '事件配置 (事件类型、条件等)',

    -- 状态
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    next_trigger_time DATETIME COMMENT '下次触发时间',

    -- 审计字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uk_workflow_type (workflow_id, trigger_type),
    INDEX idx_enabled (enabled),
    INDEX idx_next_trigger (next_trigger_time),
    FOREIGN KEY (workflow_id) REFERENCES workflow(id)
);
```

---

## 6. 流程引擎实现

### 6.1 JSON到DAG转换流程

```
┌─────────────────────────────────────────────────────────────────┐
│                  LogicFlow JSON (draft字段)                  │
├─────────────────────────────────────────────────────────────────┤
│  {                                                        │
│    "nodes": [...],       # 节点列表                       │
│    "edges": [...]        # 边列表                           │
│  }                                                         │
└────────────────────┬────────────────────────────────────────────┘
                     │ 解析
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│             WorkflowDefinition (领域模型)                        │
├─────────────────────────────────────────────────────────────────┤
│  - 解析nodes为WorkflowNode列表                              │
│  - 解析edges为WorkflowEdge列表                               │
│  - 构建邻接表（adjacency list）                              │
└────────────────────┬────────────────────────────────────────────┘
                     │ 验证
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                验证阶段                                       │
├─────────────────────────────────────────────────────────────────┤
│  1. 入口节点检查：确保至少有一个入口节点                      │
│  2. 节点配置检查：所有节点必须配置完整                          │
│  3. 连接完整性检查：所有边连接的节点必须存在                      │
│  4. 循环依赖检测：确保DAG无环                                  │
└────────────────────┬────────────────────────────────────────────┘
                     │ 转换
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              ExecutionDAG (执行DAG)                           │
├─────────────────────────────────────────────────────────────────┤
│  - 拓扑排序后的节点顺序                                        │
│  - 层级结构（Level 0, 1, 2...）                            │
│  - 可并行执行的节点组                                           │
│  - 边的激活状态追踪                                            │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 DAG转换算法

#### 步骤1：构建邻接表

```python
def build_adjacency_list(edges: List[WorkflowEdge]) -> Dict[str, List[str]]:
    """
    构建邻接表：节点ID -> [下游节点ID列表]
    """
    adjacency = defaultdict(list)
    in_degree = defaultdict(int)  # 入度统计

    for edge in edges:
        adjacency[edge.source].append(edge.target)
        in_degree[edge.target] += 1

    return adjacency, in_degree
```

#### 步骤2：拓扑排序（Kahn算法）

```python
def topological_sort(nodes: List[str], in_degree: Dict[str, int]) -> List[str]:
    """
    Kahn算法进行拓扑排序
    返回：按依赖顺序排列的节点列表
    """
    from collections import deque

    # 找出入度为0的节点（入口节点）
    queue = deque([node_id for node_id in nodes if in_degree[node_id] == 0])
    sorted_nodes = []

    while queue:
        node_id = queue.popleft()
        sorted_nodes.append(node_id)

        # 遍历下游节点，减少入度
        for neighbor in adjacency[node_id]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # 检测循环依赖
    if len(sorted_nodes) != len(nodes):
        raise ValueError("工作流包含循环依赖")

    return sorted_nodes
```

#### 步骤3：层级分组（用于并行执行）

```python
def group_by_level(sorted_nodes: List[str], edges: List[WorkflowEdge]) -> List[List[str]]:
    """
    将节点按层级分组
    返回：[[level0_nodes], [level1_nodes], [level2_nodes], ...]
    """
    if not sorted_nodes:
        return []

    # 计算每个节点的层级
    node_levels = {}

    # 初始化：入口节点层级为0
    for node_id in sorted_nodes:
        in_edges = [e for e in edges if e.target == node_id]
        if not in_edges:  # 无入边，是入口节点
            node_levels[node_id] = 0

    # 动态规划：节点层级 = max(上游节点层级) + 1
    for node_id in sorted_nodes:
        in_edges = [e for e in edges if e.target == node_id]
        if in_edges:
            max_upstream_level = max(
                node_levels.get(edge.source, 0) for edge in in_edges
            )
            node_levels[node_id] = max_upstream_level + 1

    # 按层级分组
    max_level = max(node_levels.values())
    levels = [[] for _ in range(max_level + 1)]

    for node_id, level in node_levels.items():
        levels[level].append(node_id)

    return levels
```

### 6.3 执行流程

#### 完整执行流程图

```
开始触发
    │
    ▼
┌──────────────────────┐
│ 1. Workflow Manager  │
│    加载工作流定义     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 2. JSON → DAG转换   │
│    验证 + 拓扑排序   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 3. 创建工作流实例   │
│    初始化执行上下文     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 4. Workflow Executor│
│    执行DAG          │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 5. 逐层执行节点      │
│    Level 0,1,2...  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 6. 并行执行同层节点   │
│    asyncio.gather()  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 7. 节点执行器处理    │
│    输入 → 执行 → 输出 │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 8. 结果传递          │
│    传递给下游节点     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 9. 更新执行上下文     │
│    写入执行日志        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 10. 完成或错误处理   │
│     更新实例状态      │
└──────────────────────┘
```

---

## 7. 触发机制设计

### 7.1 触发类型

#### 7.1.1 定时触发（Schedule Trigger）

**支持类型**：
1. **schedule_once**：一次性定时
   - 用户指定具体时间戳
   - 到达时间触发一次
   - 触发后自动禁用

2. **schedule_repeat**：重复定时
   - 使用cron表达式
   - 支持标准5字段cron（分 时 日 月 周）
   - 示例：`0 9 * * *` 每天上午9点

**实现方案**：APScheduler

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

class WorkflowScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.scheduler.start()

    async def register_workflow(self, workflow_id: str, schedule_config: dict):
        """注册定时工作流"""
        if schedule_config['type'] == 'once':
            # 一次性定时：使用DateTrigger
            trigger_time = schedule_config['timestamp']
            self.scheduler.add_job(
                self._trigger_workflow,
                'date',
                run_date=trigger_time,
                args=[workflow_id, {'type': 'schedule'}]
            )

        elif schedule_config['type'] == 'repeat':
            # 重复定时：使用CronTrigger
            cron_expr = schedule_config['cron']
            self.scheduler.add_job(
                self._trigger_workflow,
                'cron',
                args=[workflow_id, {'type': 'schedule'}],
                **parse_cron_expression(cron_expr)
            )

    async def _trigger_workflow(self, workflow_id: str, trigger_context: dict):
        """触发工作流"""
        manager = WorkflowManager()
        await manager.trigger_workflow(workflow_id, trigger_context)
```

**cron表达式解析**：

```python
def parse_cron_expression(cron: str) -> dict:
    """
    解析cron表达式为APScheduler参数
    格式: "分 时 日 月 周"
    示例: "0 9 * * *" -> 每天上午9点
    """
    parts = cron.split()
    return {
        'minute': parts[0],
        'hour': parts[1],
        'day': parts[2],
        'month': parts[3],
        'day_of_week': parts[4]
    }
```

#### 7.1.2 事件触发（Event Trigger）

**事件类型**：

| 事件类别 | 事件类型 | 示例 | 触发时机 |
|---------|---------|------|---------|
| **用户事件** | user_register | 用户注册 | 用户完成注册 |
| | user_login | 用户登录 | 用户登录系统 |
| | user_purchase | 购买完成 | 用户完成购买 |
| **行为事件** | page_view | 页面浏览 | 用户访问页面 |
| | button_click | 按钮点击 | 用户点击按钮 |
| | form_submit | 表单提交 | 用户提交表单 |
| **自定义事件** | custom_event | 自定义事件 | 业务自定义 |

**实现方案**：Redis Pub/Sub

```python
import redis.asyncio as aioredis
import json

class EventListener:
    def __init__(self):
        self.redis = aioredis.from_url("redis://localhost")
        self.subscribed = False

    async def start(self):
        """启动事件监听"""
        if not self.subscribed:
            await self.subscribe()
            self.subscribed = True

            # 启动消息处理循环
            asyncio.create_task(self._message_loop())

    async def subscribe(self):
        """订阅事件频道"""
        channels = ['user:*', 'behavior:*', 'custom:*']
        pubsub = self.redis.pubsub()

        await pubsub.subscribe(*channels)
        self.pubsub = pubsub

    async def _message_loop(self):
        """消息处理循环"""
        async for message in self.pubsub.listen():
            if message['type'] == 'message':
                await self._handle_event(message)

    async def _handle_event(self, message):
        """处理事件"""
        event_data = json.loads(message['data'])

        # 查找匹配的触发规则
        triggers = await self._find_matching_triggers(event_data)

        # 为每个匹配的触发规则创建工作流实例
        for trigger in triggers:
            await self._trigger_workflow(
                trigger.workflow_id,
                {
                    'type': 'event',
                    'event_data': event_data,
                    'trigger_id': trigger.id
                }
            )

    async def _find_matching_triggers(self, event_data: dict) -> List[Trigger]:
        """查找匹配的触发规则"""
        event_type = event_data['type']

        # 从数据库查询匹配的触发规则
        async with get_db_session() as session:
            triggers = await session.query(Trigger).filter(
                Trigger.event_config['event_type'] == event_type,
                Trigger.enabled == True
            ).all()

            # 评估事件条件
            matched = []
            for trigger in triggers:
                if self._evaluate_condition(trigger.event_config, event_data):
                    matched.append(trigger)

            return matched

    def _evaluate_condition(self, condition: dict, event_data: dict) -> bool:
        """评估事件条件"""
        # 实现条件评估逻辑
        # 例如：event_data['properties']['age'] > 18
        ...
```

**事件发布接口**（供其他系统调用）：

```python
class EventPublisher:
    def __init__(self):
        self.redis = aioredis.from_url("redis://localhost")

    async def publish_event(self, event_type: str, event_data: dict):
        """发布事件"""
        message = {
            'id': str(uuid4()),
            'type': event_type,
            'data': event_data,
            'timestamp': datetime.utcnow().isoformat()
        }

        channel = f"{event_type.split('_')[0]}:{event_type}"
        await self.redis.publish(channel, json.dumps(message))
```

#### 7.1.3 条件触发（Condition Trigger）

**场景**：当满足某个条件时触发

**实现方案**：与事件触发结合，增加条件评估

```python
class ConditionEvaluator:
    """条件评估器"""

    async def evaluate(
        self,
        conditions: List[dict],
        context: dict
    ) -> bool:
        """
        评估条件列表
        返回：是否全部满足
        """
        for condition in conditions:
            if not await self._evaluate_single(condition, context):
                return False
        return True

    async def _evaluate_single(self, condition: dict, context: dict) -> bool:
        """评估单个条件"""
        operator = condition['operator']  # eq, ne, gt, lt, in, contains
        field = condition['field']
        expected = condition['value']

        actual = self._get_field_value(field, context)

        if operator == 'eq':
            return actual == expected
        elif operator == 'ne':
            return actual != expected
        elif operator == 'gt':
            return actual > expected
        elif operator == 'lt':
            return actual < expected
        elif operator == 'in':
            return actual in expected
        elif operator == 'contains':
            return expected in str(actual)
        else:
            raise ValueError(f"未知操作符: {operator}")
```

### 7.2 触发管理

#### Trigger状态管理

```python
class TriggerManager:
    """触发规则管理"""

    async def enable_trigger(self, trigger_id: int):
        """启用触发规则"""
        async with get_db_session() as session:
            trigger = await session.get(Trigger, trigger_id)
            trigger.enabled = True
            await session.commit()

            # 重新注册到调度器或事件监听器
            await self._reregister(trigger)

    async def disable_trigger(self, trigger_id: int):
        """禁用触发规则"""
        async with get_db_session() as session:
            trigger = await session.get(Trigger, trigger_id)
            trigger.enabled = False
            await session.commit()

            # 从调度器或事件监听器移除
            await self._unregister(trigger)
```

---

## 8. 执行引擎实现

### 8.1 核心执行器

```python
class WorkflowExecutor:
    """工作流执行引擎"""

    def __init__(self):
        self.node_executors = self._register_node_executors()

    def _register_node_executors(self) -> Dict[str, NodeExecutor]:
        """注册节点执行器"""
        return {
            'entry-settings': TriggerNodeExecutor(),
            'delay-settings': DelayNodeExecutor(),
            'sms-notification': SmsNodeExecutor(),
            # 扩展更多节点类型...
        }

    async def execute(
        self,
        definition: WorkflowDefinition,
        context: ExecutionContext
    ) -> ExecutionResult:
        """
        执行工作流

        参数:
            definition: 工作流定义
            context: 执行上下文

        返回:
            ExecutionResult: 执行结果
        """
        # 1. 构建执行DAG
        dag = self._build_execution_dag(definition)

        # 2. 按层级执行
        for level_nodes in dag.levels:
            # 同层节点可以并行执行
            tasks = [
                self._execute_node(node_id, definition, context)
                for node_id in level_nodes
            ]

            # 等待所有节点完成
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # 检查错误
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    # 处理错误
                    await self._handle_node_error(
                        level_nodes[i],
                        result,
                        context
                    )
                    # 根据策略决定是否继续
                    if dag.stop_on_error:
                        raise WorkflowExecutionError(f"节点 {level_nodes[i]} 执行失败")

        # 3. 更新实例状态
        await self._update_instance_status(context.instance_id, 'completed')

        return ExecutionResult(
            success=True,
            context=context,
            metrics=self._collect_metrics(context)
        )

    async def _execute_node(
        self,
        node_id: str,
        definition: WorkflowDefinition,
        context: ExecutionContext
    ) -> ExecutionResult:
        """执行单个节点"""
        node = definition.get_node(node_id)

        # 获取节点执行器
        executor = self.node_executors.get(node.type)
        if not executor:
            raise ValueError(f"未知节点类型: {node.type}")

        # 获取输入数据（从上游节点）
        input_data = self._get_node_input(node_id, definition, context)

        # 执行节点
        result = await executor.execute(node, input_data, context)

        # 保存节点结果到上下文
        context.set_node_result(node_id, result.to_dict())

        # 写入执行日志
        await self._log_node_execution(node, result, context)

        return result

    def _get_node_input(
        self,
        node_id: str,
        definition: WorkflowDefinition,
        context: ExecutionContext
    ) -> dict:
        """
        获取节点输入数据
        从上游节点的输出聚合
        """
        incoming_edges = definition.get_incoming_edges(node_id)

        if not incoming_edges:
            # 入口节点，使用触发上下文
            return context.trigger_context

        # 聚合上游节点输出
        input_data = {}
        for edge in incoming_edges:
            source_result = context.get_node_result(edge.source)
            if source_result and 'output' in source_result:
                input_data[edge.target_port] = source_result['output']

        return input_data

    async def _handle_node_error(
        self,
        node_id: str,
        error: Exception,
        context: ExecutionContext
    ):
        """处理节点错误"""
        # 更新实例状态
        context.failed_nodes += 1

        # 判断是否需要重试
        node = context.definition.get_node(node_id)
        retry_config = node.properties.get('retry')

        if retry_config:
            await self._retry_node(node_id, retry_config, context)
        else:
            # 记录错误
            await self._log_node_error(node_id, error, context)
```

### 8.2 层级并行执行

```python
async def execute_level_parallel(
    self,
    node_ids: List[str],
    definition: WorkflowDefinition,
    context: ExecutionContext
) -> List[ExecutionResult]:
    """
    并行执行同一层的所有节点

    使用asyncio.gather实现并发
    """
    tasks = [
        self._execute_node(node_id, definition, context)
        for node_id in node_ids
    ]

    # gather: 等待所有任务完成
    # return_exceptions: 返回异常而不是抛出
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # 处理结果
    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            # 错误处理
            processed_results.append(ExecutionResult(
                node_id=node_ids[i],
                success=False,
                error=result
            ))
        else:
            processed_results.append(result)

    return processed_results
```

---

## 9. 节点系统设计

### 9.1 节点执行器接口

```python
from abc import ABC, abstractmethod

class NodeExecutor(ABC):
    """节点执行器基类"""

    @abstractmethod
    async def execute(
        self,
        node: WorkflowNode,
        input_data: dict,
        context: ExecutionContext
    ) -> ExecutionResult:
        """
        执行节点

        参数:
            node: 节点定义
            input_data: 输入数据
            context: 执行上下文

        返回:
            ExecutionResult: 执行结果
        """
        pass

    @abstractmethod
    def validate(self, node: WorkflowNode) -> bool:
        """验证节点配置是否有效"""
        pass

    async def get_retry_delay(
        self,
        retry_count: int,
        retry_config: dict
    ) -> float:
        """计算重试延迟（指数退避）"""
        delay = retry_config.get('initial_delay', 1)
        max_delay = retry_config.get('max_delay', 60)
        backoff = retry_config.get('backoff', 2)

        calculated_delay = delay * (backoff ** retry_count)
        return min(calculated_delay, max_delay)
```

### 9.2 延时节点执行器

```python
class DelayNodeExecutor(NodeExecutor):
    """延时节点执行器"""

    async def execute(
        self,
        node: WorkflowNode,
        input_data: dict,
        context: ExecutionContext
    ) -> ExecutionResult:
        """执行延时节点"""
        action_type = node.properties.get('actionType')

        if action_type == 'immediate':
            # 立即发送，不等待
            return ExecutionResult(
                node_id=node.id,
                success=True,
                data={'action': 'immediate'}
            )

        elif action_type == 'no_send':
            # 不发送，直接跳过
            return ExecutionResult(
                node_id=node.id,
                success=True,
                data={'action': 'skipped'}
            )

        elif action_type == 'delay':
            # 延时等待
            delay_value = node.properties.get('delayValue', 15)
            delay_unit = node.properties.get('delayUnit', 'minute')

            # 转换为秒
            delay_seconds = self._convert_to_seconds(delay_value, delay_unit)

            # 等待指定时间
            await asyncio.sleep(delay_seconds)

            return ExecutionResult(
                node_id=node.id,
                success=True,
                data={
                    'action': 'delayed',
                    'delay_seconds': delay_seconds
                }
            )

        else:
            raise ValueError(f"未知延时动作类型: {action_type}")

    def _convert_to_seconds(self, value: int, unit: str) -> int:
        """转换为秒"""
        multipliers = {
            'second': 1,
            'minute': 60,
            'hour': 3600,
            'day': 86400
        }
        return value * multipliers.get(unit, 1)

    def validate(self, node: WorkflowNode) -> bool:
        """验证节点配置"""
        action_type = node.properties.get('actionType')
        if action_type == 'delay':
            delay_value = node.properties.get('delayValue')
            delay_unit = node.properties.get('delayUnit')
            return delay_value is not None and delay_unit is not None
        return True
```

### 9.3 短信节点执行器

```python
class SmsNodeExecutor(NodeExecutor):
    """短信节点执行器"""

    def __init__(self):
        self.sms_clients = {
            'aliyun': AliyunSmsClient(),
            'tencent': TencentSmsClient(),
            'mengwang': MengwangSmsClient()
        }

    async def execute(
        self,
        node: WorkflowNode,
        input_data: dict,
        context: ExecutionContext
    ) -> ExecutionResult:
        """执行短信发送"""
        channel = node.properties.get('channel')
        config_type = node.properties.get('configType')

        # 获取短信客户端
        sms_client = self.sms_clients.get(channel)
        if not sms_client:
            raise ValueError(f"未知短信通道: {channel}")

        # 构建短信内容
        content = await self._build_sms_content(node, input_data, context)

        # 发送短信
        try:
            result = await sms_client.send(
                phone_number=self._get_phone_number(input_data, context),
                content=content,
                template_id=node.properties.get('templateId')
            )

            return ExecutionResult(
                node_id=node.id,
                success=True,
                data={
                    'channel': channel,
                    'sent_at': datetime.utcnow().isoformat(),
                    'message_id': result.get('message_id')
                }
            )

        except Exception as e:
            # 短信发送失败，记录错误
            return ExecutionResult(
                node_id=node.id,
                success=False,
                error=e,
                data={'channel': channel}
            )

    async def _build_sms_content(
        self,
        node: WorkflowNode,
        input_data: dict,
        context: ExecutionContext
    ) -> str:
        """构建短信内容（支持变量替换）"""
        config_type = node.properties.get('configType')

        if config_type == 'template':
            # 使用模板
            return await self._render_template(
                node.properties.get('templateId'),
                context
            )
        else:
            # 直接内容（支持变量替换）
            content = node.properties.get('content', '')

            # 变量替换：{variable_name} -> value
            return self._replace_variables(content, context)

    def _replace_variables(self, content: str, context: ExecutionContext) -> str:
        """变量替换"""
        import re

        def replace_match(match):
            var_name = match.group(1)
            value = context.get_variable(var_name)
            return str(value) if value is not None else match.group(0)

        # 匹配 {variable_name} 格式
        pattern = r'\{(\w+)\}'
        return re.sub(pattern, replace_match, content)
```

### 9.4 进入设置节点执行器

```python
class TriggerNodeExecutor(NodeExecutor):
    """进入设置节点执行器（触发器节点）"""

    async def execute(
        self,
        node: WorkflowNode,
        input_data: dict,
        context: ExecutionContext
    ) -> ExecutionResult:
        """
        执行触发器节点
        主要用于初始化受众用户
        """
        flow_type = node.properties.get('flowType')
        audience_config = node.properties.get('audience')

        # 根据受众配置获取目标用户
        target_users = await self._get_target_users(audience_config, context)

        # 保存到上下文供后续节点使用
        context.set_variable('target_users', target_users)
        context.set_variable('flow_type', flow_type)

        return ExecutionResult(
            node_id=node.id,
            success=True,
            data={
                'flow_type': flow_type,
                'target_count': len(target_users)
            }
        )

    async def _get_target_users(
        self,
        audience_config: dict,
        context: ExecutionContext
    ) -> List[dict]:
        """
        获取目标用户
        根据受众配置（属性、行为、序列条件）查询用户
        """
        # 1. 属性条件
        if audience_config.get('propertyEnabled'):
            users = await self._filter_by_properties(
                audience_config['propertyConditions']
            )
        else:
            users = await self._get_all_users()

        # 2. 行为条件
        if audience_config.get('behaviorEnabled'):
            users = await self._filter_by_behaviors(
                users,
                audience_config['behaviorConditions']
            )

        # 3. 序列条件
        if audience_config.get('sequenceEnabled'):
            users = await self._filter_by_sequence(
                users,
                audience_config['sequenceConditions']
            )

        return users
```

---

## 10. 状态管理与上下文传递

### 10.1 执行上下文（ExecutionContext）

#### 变量作用域

```python
class ExecutionContext:
    """执行上下文"""

    # 变量作用域
    class VariableScope(Enum):
        GLOBAL = 'global'      # 全局变量（工作流级别）
        INSTANCE = 'instance'    # 实例变量（实例级别）
        NODE = 'node'          # 节点变量（节点级别）

    def __init__(self, instance_id: str):
        self.instance_id = instance_id

        # 多层变量存储
        self.variables = {
            self.VariableScope.GLOBAL: {},   # 全局变量
            self.VariableScope.INSTANCE: {},  # 实例变量
            self.VariableScope.NODE: {}      # 节点变量 {node_id: {...}}
        }

        # 节点执行结果缓存
        self.node_results = {}

        # 共享数据
        self.shared_data = {}

    def set_variable(
        self,
        key: str,
        value: Any,
        scope: VariableScope = VariableScope.INSTANCE,
        node_id: str = None
    ):
        """设置变量"""
        if scope == self.VariableScope.NODE and node_id:
            if node_id not in self.variables[scope]:
                self.variables[scope][node_id] = {}
            self.variables[scope][node_id][key] = value
        else:
            self.variables[scope][key] = value

    def get_variable(
        self,
        key: str,
        scope: VariableScope = VariableScope.INSTANCE,
        node_id: str = None,
        default: Any = None
    ) -> Any:
        """
        获取变量
        按作用域优先级：NODE > INSTANCE > GLOBAL
        """
        # 节点作用域
        if scope == self.VariableScope.NODE and node_id:
            if node_id in self.variables[scope]:
                return self.variables[scope][node_id].get(key, default)

        # 实例作用域
        if key in self.variables[self.VariableScope.INSTANCE]:
            return self.variables[self.VariableScope.INSTANCE][key]

        # 全局作用域
        return self.variables[self.VariableScope.GLOBAL].get(key, default)
```

#### 上下文持久化（Redis）

```python
class ContextManager:
    """上下文管理器（Redis持久化）"""

    def __init__(self, redis_client):
        self.redis = redis_client
        self.ttl = 3600  # 上下文过期时间1小时

    async def save_context(self, context: ExecutionContext):
        """保存上下文到Redis"""
        key = f"workflow:context:{context.instance_id}"

        data = {
            'variables': context.variables,
            'node_results': context.node_results,
            'shared_data': context.shared_data,
            'updated_at': datetime.utcnow().isoformat()
        }

        await self.redis.setex(key, self.ttl, json.dumps(data))

    async def load_context(self, instance_id: str) -> ExecutionContext:
        """从Redis加载上下文"""
        key = f"workflow:context:{instance_id}"

        data_str = await self.redis.get(key)
        if not data_str:
            return None

        data = json.loads(data_str)

        context = ExecutionContext(instance_id)
        context.variables = data['variables']
        context.node_results = data['node_results']
        context.shared_data = data['shared_data']

        return context

    async def update_variable(
        self,
        instance_id: str,
        key: str,
        value: Any
    ):
        """更新单个变量（部分更新）"""
        key = f"workflow:context:{instance_id}"

        # 使用Redis HINCRBY或HSET部分更新
        await self.redis.hset(key, f"variables.instance.{key}", json.dumps(value))
```

### 10.2 节点间数据传递

#### 数据传递机制

```
┌──────────────┐      edge: output_port → target_port
│  Node A     │──────────────────────────────────────▶
│  Output:     │
│  {           │                              ┌──────────────┐
│   "name": "  │                              │  Node B     │
│    "Alice",   │                              │  Input:      │
│    "age": 25  │                              │  {           │
│   }           │                              │   "name":    │
└──────────────┘                              │    "Alice"   │
                                              │   }         │
                                              └──────────────┘
```

#### 数据合并策略

```python
class DataMerger:
    """数据合并器"""

    @staticmethod
    def merge_inputs(
        input_data: dict,
        merge_strategy: str = 'replace'
    ) -> dict:
        """
        合并输入数据

        策略:
        - replace: 直接替换
        - merge: 递归合并
        - append: 数组追加
        """
        if merge_strategy == 'replace':
            return input_data.copy()

        elif merge_strategy == 'merge':
            # 递归合并
            result = {}
            DataMerger._recursive_merge(result, input_data)
            return result

        elif merge_strategy == 'append':
            # 数组追加
            result = {}
            for key, value in input_data.items():
                if key in result:
                    if isinstance(result[key], list):
                        result[key].extend(value)
                    else:
                        result[key] = [result[key], value]
                else:
                    result[key] = value
            return result

        else:
            raise ValueError(f"未知合并策略: {merge_strategy}")

    @staticmethod
    def _recursive_merge(target: dict, source: dict):
        """递归合并"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                DataMerger._recursive_merge(target[key], value)
            else:
                target[key] = value
```

---

## 11. 错误处理与重试机制

### 11.1 节点级错误处理

#### 错误类型

```python
class WorkflowErrorType(Enum):
    """错误类型"""
    CONFIGURATION_ERROR = 'configuration_error'  # 配置错误
    EXECUTION_ERROR = 'execution_error'          # 执行错误
    TIMEOUT_ERROR = 'timeout_error'              # 超时错误
    VALIDATION_ERROR = 'validation_error'        # 验证错误

class WorkflowError(Exception):
    """工作流错误"""

    def __init__(
        self,
        message: str,
        error_type: WorkflowErrorType,
        node_id: str = None,
        traceback: str = None
    ):
        self.message = message
        self.error_type = error_type
        self.node_id = node_id
        self.traceback = traceback
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            'message': self.message,
            'type': self.error_type.value,
            'node_id': self.node_id,
            'traceback': self.traceback,
            'timestamp': datetime.utcnow().isoformat()
        }
```

#### 错误处理策略

```python
class ErrorHandler:
    """错误处理器"""

    def __init__(self):
        self.handlers = {
            WorkflowErrorType.CONFIGURATION_ERROR: self._handle_configuration_error,
            WorkflowErrorType.EXECUTION_ERROR: self._handle_execution_error,
            WorkflowErrorType.TIMEOUT_ERROR: self._handle_timeout_error,
            WorkflowErrorType.VALIDATION_ERROR: self._handle_validation_error
        }

    async def handle(
        self,
        error: WorkflowError,
        context: ExecutionContext,
        node: WorkflowNode
    ):
        """处理错误"""
        handler = self.handlers.get(error.error_type)
        if handler:
            await handler(error, context, node)

    async def _handle_configuration_error(
        self,
        error: WorkflowError,
        context: ExecutionContext,
        node: WorkflowNode
    ):
        """处理配置错误"""
        # 配置错误不可恢复，直接失败
        await self._log_error(error, context)
        raise WorkflowExecutionError(
            f"节点 {node.id} 配置错误: {error.message}"
        )

    async def _handle_execution_error(
        self,
        error: WorkflowError,
        context: ExecutionContext,
        node: WorkflowNode
    ):
        """处理执行错误"""
        # 检查重试配置
        retry_config = node.properties.get('retry')

        if retry_config:
            # 启用重试
            await self._retry_node(error, context, node, retry_config)
        else:
            # 不重试，记录错误继续执行
            await self._log_error(error, context)
            # 根据工作流配置决定是否停止
            if context.definition.stop_on_error:
                raise WorkflowExecutionError(
                    f"节点 {node.id} 执行失败: {error.message}"
                )

    async def _handle_timeout_error(
        self,
        error: WorkflowError,
        context: ExecutionContext,
        node: WorkflowNode
    ):
        """处理超时错误"""
        # 超时可以重试
        await self._retry_node(error, context, node, {
            'max_retries': 3,
            'initial_delay': 1,
            'backoff': 2
        })
```

### 11.2 重试机制

#### 重试配置

```python
@dataclass
class RetryConfig:
    """重试配置"""
    max_retries: int = 3              # 最大重试次数
    initial_delay: float = 1.0        # 初始延迟（秒）
    max_delay: float = 60.0            # 最大延迟（秒）
    backoff: float = 2.0               # 退避系数
    retry_on: List[str] = None         # 可重试的错误类型

    def get_retry_delay(self, retry_count: int) -> float:
        """计算重试延迟（指数退避）"""
        delay = self.initial_delay * (self.backoff ** retry_count)
        return min(delay, self.max_delay)
```

#### 重试执行器

```python
class RetryExecutor:
    """重试执行器"""

    async def execute_with_retry(
        self,
        executor_func: Callable,
        node: WorkflowNode,
        context: ExecutionContext
    ) -> ExecutionResult:
        """
        带重试的执行

        参数:
            executor_func: 执行函数
            node: 节点定义
            context: 执行上下文

        返回:
            ExecutionResult: 执行结果
        """
        retry_config = RetryConfig(**node.properties.get('retry', {}))
        retry_count = 0

        while retry_count <= retry_config.max_retries:
            try:
                # 执行节点
                result = await executor_func(node, context)

                # 成功，返回结果
                if result.success:
                    if retry_count > 0:
                        # 记录重试成功
                        await self._log_retry_success(node, retry_count)
                    return result

            except Exception as e:
                # 失败，判断是否可重试
                error = self._convert_to_workflow_error(e)
                if retry_count == retry_config.max_retries:
                    # 达到最大重试次数，失败
                    await self._log_retry_failure(node, error, retry_count)
                    return ExecutionResult(
                        node_id=node.id,
                        success=False,
                        error=error
                    )

                # 可重试，等待后重试
                await self._log_retry(node, error, retry_count + 1)

                delay = retry_config.get_retry_delay(retry_count)
                await asyncio.sleep(delay)

            retry_count += 1

        return ExecutionResult(
            node_id=node.id,
            success=False,
            error=WorkflowError(
                message="达到最大重试次数",
                error_type=WorkflowErrorType.EXECUTION_ERROR
            )
        )
```

### 11.3 工作流级错误处理

#### 错误恢复策略

```python
class WorkflowRecovery:
    """工作流恢复"""

    async def recover_from_failure(
        self,
        instance_id: str,
        error: WorkflowError
    ):
        """从失败中恢复"""
        # 1. 获取实例状态
        instance = await self._get_instance(instance_id)

        # 2. 根据错误类型决定恢复策略
        if error.error_type == WorkflowErrorType.CONFIGURATION_ERROR:
            # 配置错误：标记失败，人工介入
            await self._mark_as_failed(instance_id, error)

        elif error.error_type == WorkflowErrorType.EXECUTION_ERROR:
            # 执行错误：根据工作流配置
            definition = await self._get_workflow_definition(instance.workflow_id)

            if definition.recovery_strategy == 'resume':
                # 从失败节点恢复
                await self._resume_from_node(instance, error.node_id)
            elif definition.recovery_strategy == 'restart':
                # 重新开始
                await self._restart_workflow(instance)
            else:
                # 默认：标记失败
                await self._mark_as_failed(instance_id, error)
```

---

## 12. 性能优化与扩展性

### 12.1 并发执行优化

#### 节点并行度控制

```python
class ParallelExecutor:
    """并行执行器（带并发度控制）"""

    def __init__(self, max_concurrency: int = 10):
        self.semaphore = asyncio.Semaphore(max_concurrency)

    async def execute_parallel(
        self,
        tasks: List[Coroutine]
    ) -> List[Any]:
        """
        并行执行任务（限制并发数）
        """
        async def limited_execute(task):
            async with self.semaphore:
                return await task

        # 并发执行所有任务（受信号量限制）
        return await asyncio.gather(
            *[limited_execute(task) for task in tasks],
            return_exceptions=True
        )
```

#### 批处理优化

```python
class BatchProcessor:
    """批处理器"""

    async def process_nodes_in_batch(
        self,
        node_ids: List[str],
        batch_size: int = 100
    ) -> List[ExecutionResult]:
        """批量处理节点"""
        results = []

        for i in range(0, len(node_ids), batch_size):
            batch = node_ids[i:i + batch_size]

            # 并行执行批次
            batch_results = await asyncio.gather(
                *[self._execute_node(node_id) for node_id in batch],
                return_exceptions=True
            )

            results.extend(batch_results)

        return results
```

### 12.2 缓存策略

#### 工作流定义缓存

```python
class WorkflowCache:
    """工作流定义缓存"""

    def __init__(self, redis_client, ttl: int = 3600):
        self.redis = redis_client
        self.ttl = ttl

    async def get_workflow(self, workflow_id: str) -> Optional[WorkflowDefinition]:
        """获取工作流定义（带缓存）"""
        key = f"workflow:definition:{workflow_id}"

        # 先查缓存
        cached = await self.redis.get(key)
        if cached:
            return json.loads(cached)

        # 缓存未命中，从数据库加载
        definition = await self._load_from_db(workflow_id)

        # 写入缓存
        if definition:
            await self.redis.setex(key, self.ttl, json.dumps(definition))

        return definition

    async def invalidate_workflow(self, workflow_id: str):
        """失效工作流缓存"""
        key = f"workflow:definition:{workflow_id}"
        await self.redis.delete(key)
```

#### 触发规则缓存

```python
class TriggerCache:
    """触发规则缓存"""

    def __init__(self, redis_client, ttl: int = 1800):
        self.redis = redis_client
        self.ttl = ttl

    async def get_triggers_by_event_type(
        self,
        event_type: str
    ) -> List[dict]:
        """获取触发规则（按事件类型）"""
        key = f"workflow:triggers:{event_type}"

        cached = await self.redis.get(key)
        if cached:
            return json.loads(cached)

        # 从数据库加载
        triggers = await self._load_triggers_from_db(event_type)

        # 写入缓存
        await self.redis.setex(key, self.ttl, json.dumps(triggers))

        return triggers

    async def invalidate_event_type(self, event_type: str):
        """失效事件类型的触发规则缓存"""
        key = f"workflow:triggers:{event_type}"
        await self.redis.delete(key)
```

### 12.3 数据库优化

#### 索引策略

```sql
-- workflow表索引
CREATE INDEX idx_workflow_status ON workflow(status);
CREATE INDEX idx_workflow_type ON workflow(type);
CREATE INDEX idx_workflow_published_at ON workflow(published_at);

-- workflow_instance表索引
CREATE INDEX idx_instance_status ON workflow_instance(status);
CREATE INDEX idx_instance_workflow_started_at ON workflow_instance(workflow_id, started_at);
CREATE INDEX idx_instance_profile ON workflow_instance(profile_id);

-- workflow_execution_log表索引
CREATE INDEX idx_log_instance_started_at ON workflow_execution_log(instance_id, started_at);
CREATE INDEX idx_log_node_started_at ON workflow_execution_log(node_id, started_at);
CREATE INDEX idx_log_status ON workflow_execution_log(status);
```

#### 分区表（按时间分区）

```sql
-- workflow_execution_log按月分区
ALTER TABLE workflow_execution_log
PARTITION BY RANGE (YEAR(started_at) * 100 + MONTH(started_at));

-- 创建分区
CREATE TABLE workflow_execution_log_202601 PARTITION OF workflow_execution_log
FOR VALUES FROM (202601) TO (202602);
```

### 12.4 横向扩展

#### 执行器集群

```
┌─────────────────────────────────────────────────────────┐
│              Load Balancer (Nginx)                │
└────┬────────────┬────────────┬────────────┬────┘
     │            │            │            │
     ▼            ▼            ▼            ▼
┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
│Worker 1│  │Worker 2│  │Worker 3│  │Worker 4│
│Celery  │  │Celery  │  │Celery  │  │Celery  │
└────┬───┘  └────┬───┘  └────┬───┘  └────┬───┘
     │            │            │            │
     └────────────┴────────────┴────────────┘
                  │
                  ▼
           ┌──────────────┐
           │   Redis     │
           │   (Broker + │
           │    Store)   │
           └──────────────┘
```

#### Celery分布式任务队列

```python
from celery import Celery

celery_app = Celery('bastion_workflow', broker='redis://localhost:6379/0')

@celery_app.task(bind=True)
def execute_workflow_task(self, instance_id: str):
    """
    执行工作流任务（Celery Worker执行）
    """
    try:
        executor = WorkflowExecutor()

        # 加载实例
        instance = executor.get_instance(instance_id)

        # 加载工作流定义
        definition = executor.get_workflow_definition(instance.workflow_id)

        # 恢复上下文
        context = executor.load_context(instance_id)

        # 执行工作流
        result = executor.execute(definition, context)

        return result.to_dict()

    except Exception as e:
        # 任务失败，自动重试
        self.retry(exc=e, countdown=60, max_retries=3)
```

---

## 13. 监控与可观测性

### 13.1 执行指标收集

#### 实时指标

```python
class MetricsCollector:
    """指标收集器"""

    def __init__(self):
        self.prometheus_client = PrometheusPushGateway(
            'http://prometheus-pushgateway:9091'
        )

    async def record_execution(
        self,
        instance_id: str,
        workflow_id: str,
        metrics: dict
    ):
        """记录执行指标"""
        # 工作流执行指标
        self.prometheus_client.push({
            'workflow_execution_duration_seconds': metrics['duration'],
            'workflow_total_nodes': metrics['total_nodes'],
            'workflow_executed_nodes': metrics['executed_nodes'],
            'workflow_failed_nodes': metrics['failed_nodes']
        }, job_name='workflow_executor')

        # 节点执行指标
        for node_metrics in metrics['nodes']:
            self.prometheus_client.push({
                'node_execution_duration_seconds': node_metrics['duration'],
                'node_execution_status': 1 if node_metrics['success'] else 0
            }, job_name='node_executor')

    async def record_trigger(self, trigger_type: str, workflow_id: str):
        """记录触发指标"""
        self.prometheus_client.push({
            'workflow_trigger_total': 1
        }, job_name='workflow_trigger')
```

#### 关键指标

| 指标名称 | 类型 | 描述 | 告警阈值 |
|---------|------|------|----------|
| workflow_execution_duration_seconds | Histogram | 工作流执行耗时 | > 300秒 |
| workflow_trigger_total | Counter | 触发次数 | - |
| workflow_execution_success_total | Counter | 成功次数 | - |
| workflow_execution_failure_total | Counter | 失败次数 | - |
| node_execution_duration_seconds | Histogram | 节点执行耗时 | > 60秒 |
| workflow_active_instances | Gauge | 活跃实例数 | > 1000 |

### 13.2 日志收集

#### 结构化日志

```python
import structlog

# 配置structlog
structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger(__name__)

# 记录工作流执行日志
logger.info(
    "workflow_execution_started",
    instance_id=instance_id,
    workflow_id=workflow_id,
    trigger_type=trigger_type,
    trigger_context=trigger_context
)
```

#### 日志格式示例

```json
{
  "event": "workflow_execution_started",
  "timestamp": "2026-01-21T14:30:00Z",
  "level": "info",
  "logger": "bastion.workflow.executor",
  "instance_id": "uuid-1",
  "workflow_id": "uuid-2",
  "trigger_type": "schedule",
  "trigger_context": {...}
}
```

### 13.3 实例监控

#### 实例状态实时追踪

```python
class InstanceMonitor:
    """实例监控器"""

    def __init__(self, redis_client):
        self.redis = redis_client
        self.pubsub = redis_client.pubsub()

    async def track_instance(self, instance_id: str):
        """追踪实例状态变更"""
        channel = f"workflow:instance:{instance_id}:status"

        await self.pubsub.subscribe(channel)

        # 状态变更处理
        async for message in self.pubsub.listen():
            if message['type'] == 'message':
                status_change = json.loads(message['data'])
                await self._handle_status_change(status_change)

    async def _handle_status_change(self, change: dict):
        """处理状态变更"""
        instance_id = change['instance_id']
        old_status = change['old_status']
        new_status = change['new_status']

        # 记录状态变更
        logger.info(
            "instance_status_changed",
            instance_id=instance_id,
            old_status=old_status,
            new_status=new_status
        )

        # 发送通知（超时、失败等）
        if new_status == 'failed':
            await self._send_failure_alert(instance_id)
        elif new_status == 'timeout':
            await self._send_timeout_alert(instance_id)
```

---

## 14. 安全与权限控制

### 14.1 工作流权限管理

#### 权限模型

```python
class WorkflowPermission(Enum):
    """工作流权限"""
    VIEW = 'view'              # 查看工作流
    EDIT = 'edit'              # 编辑工作流
    PUBLISH = 'publish'          # 发布工作流
    TRIGGER = 'trigger'        # 触发工作流
    DELETE = 'delete'           # 删除工作流
    VIEW_INSTANCES = 'view_instances'  # 查看执行实例

@dataclass
class WorkflowACL:
    """工作流访问控制列表"""
    workflow_id: str
    owner: str                        # 所有者
    editors: List[str] = None         # 编辑者列表
    viewers: List[str] = None         # 查看者列表
    trigger_allowed: bool = True       # 是否允许触发

    def check_permission(
        self,
        user_id: str,
        permission: WorkflowPermission
    ) -> bool:
        """检查用户权限"""
        if self.owner == user_id:
            return True  # 所有者拥有所有权限

        if permission == WorkflowPermission.VIEW:
            return user_id in (self.viewers or [])

        if permission == WorkflowPermission.EDIT:
            return user_id in (self.editors or [])

        if permission == WorkflowPermission.PUBLISH:
            return user_id in (self.editors or [])

        if permission == WorkflowPermission.TRIGGER:
            return self.trigger_allowed

        return False
```

### 14.2 敏感数据保护

#### 数据脱敏

```python
class DataMasking:
    """数据脱敏"""

    SENSITIVE_FIELDS = [
        'phone', 'mobile', 'telephone',
        'email', 'id_card', 'idcard',
        'password', 'secret'
    ]

    @staticmethod
    def mask_data(data: dict) -> dict:
        """脱敏敏感数据"""
        masked = data.copy()

        for field in DataMasking.SENSITIVE_FIELDS:
            if field in masked:
                masked[field] = DataMasking._mask_value(
                    masked[field]
                )

        return masked

    @staticmethod
    def _mask_value(value: str) -> str:
        """脱敏单个值"""
        if not value or len(value) <= 4:
            return '****'

        return value[:2] + '****' + value[-2:]
```

#### 日志审计

```python
class AuditLogger:
    """审计日志"""

    async def log_workflow_action(
        self,
        user_id: str,
        workflow_id: str,
        action: str,
        details: dict
    ):
        """记录工作流操作审计"""
        await self._insert_audit_log({
            'user_id': user_id,
            'resource_type': 'workflow',
            'resource_id': workflow_id,
            'action': action,
            'details': details,
            'ip_address': self._get_client_ip(),
            'user_agent': self._get_user_agent(),
            'timestamp': datetime.utcnow()
        })
```

---

## 15. 实施路径

### 15.1 实施阶段

#### Phase 1: 核心引擎（4周）

**目标**：实现基础的工作流执行引擎

**任务**：
1. ✅ 数据库表设计
   - 创建workflow_instance表
   - 创建workflow_execution_log表
   - 创建workflow_trigger表
   - 添加索引

2. ✅ 领域模型实现
   - WorkflowDefinition
   - WorkflowNode
   - WorkflowEdge
   - WorkflowInstance
   - ExecutionContext

3. ✅ DAG转换器
   - JSON到DAG解析
   - 拓扑排序算法
   - 层级分组算法
   - 循环依赖检测

4. ✅ 核心执行器
   - WorkflowExecutor基础实现
   - 节点执行顺序控制
   - 上下文传递
   - 基础日志记录

**验收标准**：
- 能够加载已发布的工作流定义
- 能够转换JSON为可执行DAG
- 能够顺序执行节点（单线程）
- 基础执行日志正常记录

#### Phase 2: 触发机制（3周）

**目标**：实现定时和事件触发

**任务**：
1. ✅ 定时触发器
   - 集成APScheduler
   - 实现schedule_once触发
   - 实现schedule_repeat触发
   - cron表达式解析

2. ✅ 事件监听器
   - Redis Pub/Sub集成
   - 事件订阅
   - 触发规则匹配
   - 事件条件评估

3. ✅ 手动触发API
   - POST /api/v1/flow/{id}/start
   - 触发上下文传递
   - 实例创建和执行

**验收标准**：
- 定时任务正常触发工作流
- 事件监听器正常接收事件
- 能够手动触发工作流执行

#### Phase 3: 节点执行器（3周）

**目标**：实现各类节点的执行逻辑

**任务**：
1. ✅ 节点执行器接口
   - NodeExecutor基类
   - execute()抽象方法
   - validate()验证方法

2. ✅ 延时节点
   - DelayNodeExecutor
   - 支持immediate/no_send/delay
   - 时间单位转换

3. ✅ 短信节点
   - SmsNodeExecutor
   - 多通道支持（阿里云、腾讯云等）
   - 模板渲染和变量替换

4. ✅ 进入设置节点
   - TriggerNodeExecutor
   - 受众用户查询
   - 上下文初始化

**验收标准**：
- 所有节点类型能够正确执行
- 节点输入输出正确传递
- 节点配置验证有效

#### Phase 4: 高级特性（4周）

**目标**：实现并行执行、错误处理、重试

**任务**：
1. ✅ 并行执行优化
   - 同层节点并行执行
   - 并发度控制
   - asyncio.gather实现

2. ✅ 错误处理
   - WorkflowError类型定义
   - ErrorHandler实现
   - 错误策略配置

3. ✅ 重试机制
   - RetryConfig配置
   - RetryExecutor实现
   - 指数退避算法

4. ✅ 条件节点（可选）
   - ConditionNodeExecutor
   - 条件评估器
   - 分支路由

**验收标准**：
- 支持同层节点并行执行
- 节点失败能正确处理
- 支持自动重试
- 支持条件分支

#### Phase 5: 性能与监控（2周）

**目标**：优化性能并添加监控

**任务**：
1. ✅ 缓存优化
   - WorkflowCache实现
   - TriggerCache实现
   - Redis缓存集成

2. ✅ 数据库优化
   - 索引优化
   - 分区表设计
   - 慢查询优化

3. ✅ 指标收集
   - MetricsCollector实现
   - Prometheus集成
   - 关键指标定义

4. ✅ 日志系统
   - structlog集成
   - 结构化日志
   - 日志分级

**验收标准**：
- 工作流定义命中缓存>80%
- 数据库查询性能提升50%
- 指标正常收集和展示
- 日志完整记录执行过程

#### Phase 6: 集成与部署（1周）

**目标**：集成到现有系统并部署

**任务**：
1. ✅ Celery集成
   - 配置Celery Worker
   - execute_workflow_task任务
   - Redis Broker配置

2. ✅ 前端集成
   - 实例列表页面
   - 实例详情页面
   - 执行日志查看

3. ✅ 部署文档
   - 部署步骤
   - 环境变量配置
   - 故障排查指南

**验收标准**：
- Celery Worker正常运行
- 前端能查看实例和日志
- 部署文档完整

### 15.2 技术风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| DAG循环依赖导致死锁 | 高 | 实施严格的循环检测 |
| 并发执行的数据竞争 | 中 | 使用锁机制和事务 |
| Redis单点故障 | 高 | 部署Redis集群 |
| 节点执行超时 | 中 | 设置全局超时时间 |
| 大规模工作流内存溢出 | 中 | 实现工作流分片执行 |
| Celery任务堆积 | 中 | 监控队列长度，自动扩容 |

### 15.3 关键里程碑

| 里程碑 | 时间 | 交付物 |
|-------|------|--------|
| M1: 核心引擎完成 | Week 4 | 可顺序执行的工作流引擎 |
| M2: 触发机制完成 | Week 7 | 定时+事件触发可用 |
| M3: 节点执行器完成 | Week 10 | 3种节点类型可用 |
| M4: 高级特性完成 | Week 14 | 并行+错误处理+重试 |
| M5: 性能优化完成 | Week 16 | 缓存+指标+日志 |
| M6: 集成部署完成 | Week 17 | 生产环境可用 |

---

## 附录

### A. 参考资源

**开源项目**：
- Tracardi: https://github.com/Tracardi/tracardi
- Apache Airflow: https://github.com/apache/airflow
- Temporal: https://github.com/temporalio/temporal

**技术文档**：
- FastAPI官方文档: https://fastapi.tiangolo.com/
- APScheduler文档: https://apscheduler.readthedocs.io/
- Celery文档: https://docs.celeryproject.org/
- Redis Pub/Sub: https://redis.io/topics/pubsub

**设计模式**：
- DAG工作流引擎设计模式
- 事件驱动架构
- 异步编程模式（Python asyncio）

### B. 数据库表结构SQL

完整SQL脚本见 `/docs/database/schema.sql`

### C. API接口文档

工作流执行相关API见 `/docs/api/workflow-execution.md`

---

**文档维护**：本文档应随着实施进展持续更新
