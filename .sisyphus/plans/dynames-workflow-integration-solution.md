# Dynames.Enterprise.Api 工作流画布集成技术方案

> **文档版本**: v2.0 (整合版)  
> **创建日期**: 2026-01-23  
> **文档类型**: 技术集成方案文档  
> **更新内容**: 整合Tracardi/Backend/Bastion三项目研究结论

---

## 执行摘要

**核心决策**：基于对四个项目的深度分析，本方案采用"渐进式演进 + 最小侵入集成"的总体策略。

**关键发现**：
1. **Dynames.Enterprise.Api** - 生产级MA平台，完整的多租户营销策略管理体系
2. **Dynames.Enterprise.Workflow** - 基于Strategy的简单执行引擎，已支持调度和推送
3. **Tracardi** - 成熟的CDP解决方案，React.js前端+FastAPI后端+微服务架构
4. **Bastion** - 原型系统，Vue 3+LogicFlow画布，有设计器但缺执行引擎

**集成策略**：以Dynames.Enterprise.Api为主体，集成Bastion的LogicFlow画布能力，参考Tracardi的插件架构，构建生产级工作流引擎。

---


## 1. 项目背景与研究结论

### 1.1 四个项目概况对比

| 项目 | 定位 | 技术栈 | 核心能力 | 状态 |
|--------|--------|----------|----------|------|
| **Dynames.Enterprise.Api** | 生产级MA平台 | FastAPI + PostgreSQL + ClickHouse | 策略/人群/内容管理、调度 | ✅ 生产中 |
| **Dynames.Enterprise.Workflow** | 执行引擎 | FastAPI + APScheduler + 第三方通道 | 基于Strategy的推送执行 | ✅ 生产中 |
| **Tracardi** | 开源CDP参考 | React.js + FastAPI + Elasticsearch + Redis | 完整工作流系统、50+节点类型 | ✅ 参考学习 |
| **Bastion** | 原型系统 | Vue 3 + LogicFlow + FastAPI + MySQL | 可视化画布设计器 | ⚠️ 缺执行引擎 |

### 1.2 关键研究发现

#### 研究发现1：Dynames.Enterprise.Api生产架构
**核心模块分析**：
- **策略管理**：`strategy_service.py` (114KB) - 完整的CRUD、Excel导入导出、智能短信策略
- **人群管理**：`audience_service.py` (43KB) - 动态分群、SQL标签、第三方同步
- **调度服务**：`schedule_service.py` (15KB) - 时区感知调度、单次/周期执行
- **多通道支持**：SMS、微信、企微、邮件、小程序、优惠券

**数据库架构**：
- **PostgreSQL**：业务数据存储（Strategy、StrategyAction、UserSegment等）
- **ClickHouse**：高性能分析（用户标签、分群包、转化效果）
- **关键发现**：已有完整的`ScheduleInstance`表用于执行实例管理

**现有API端点**：
- `/dynames/v1/strategy/*` - 16个策略相关接口
- `/dynames/v1/segment/*` - 人群CRUD
- `/dynames/v1/content/*` - 内容/优惠券管理

#### 研究发现2：Dynames.Enterprise.Workflow执行引擎
**核心机制**：
- **双层调度**：
  1. `push_schedule_job()` - 每60秒扫描策略，生成ScheduleInstance
  2. 各通道`_poll_{channel}()` - 每60秒执行到期推送
  
- **执行流程**：
  1. 从ClickHouse查询成员（支持平台推送和智能推送）
  2. 批量发送（1000人/批）
  3. 更新实例状态

- **数据同步**：
  - 每1分钟同步StrategyExt到ClickHouse
  - 使用MD5签名检测变更
  - 自动清理过期数据

**关键洞察**：
- ✅ 已有生产级调度执行能力
- ✅ 已有APScheduler集成
- ❌ 仅支持简单线性执行，无DAG/条件分支
- ❌ 缺少事件触发机制

#### 研究发现3：Tracardi架构参考价值
**前端技术栈**：
- ❌ **重要**：Tracardi使用**React.js**（不是Vue 3）
- 工作流编辑器：独立的`tracardi-gui`仓库
- 部署方式：Docker容器，K8s集群

**后端架构**：
- **微服务架构**：FastAPI + Elasticsearch + Redis + RabbitMQ
- **数据库**：Elasticsearch（主）+ 支持多种（MySQL、PostgreSQL、MongoDB、InfluxDB）
- **消息队列**：支持RabbitMQ、MQTT、Kafka

**工作流系统**：
- **节点系统**：18大类，50+节点类型
  - Connectors（外部集成）：Mailchimp、HubSpot、Salesforce等
  - Messaging：Slack、Discord、Telegram等
  - Profile/Session/Event操作
  - 条件逻辑、数据处理
  - 时间函数、地理位置
  - 机器学习（文本分类、情感分析）
  - 分割、验证、正则、记忆、同意

- **插件架构**：
  - 继承`ActionRunner`基类
  - 生命周期：`__init__` → `async_setup` → `async_run` → `async_close`
  - 配置：单个输入、多个输出端口、表单UI

- **执行引擎**：
  - 内部状态：event、profile、session、console、metrics
  - 点号访问：`event@properties`、`profile@traits`
  - 拓扑排序执行
  - 动态状态修改

**事件驱动架构**：
- 六步处理流水线：验证 → 重塑 → 映射 → 识别 → 配置文件 → 工作流
- 路由规则：事件类型 + 触发源 → 工作流
- 事件跟踪：JS Tracker、REST API、Webhook、移动SDK

**可借鉴的模式**：
1. ✅ 插件系统架构
2. ✅ 节点生命周期管理
3. ✅ 输入/输出端口模型
4. ✅ 事件驱动触发
5. ✅ 内部状态管理

#### 研究发现4：Bastion当前实现
**前端实现**（Vue 3）：
- `FlowDesigner.vue` (1239行) - LogicFlow画布编辑器
- `logicflow-nodes.js` - 自定义节点定义
- 节点类型：EntrySettings、DelaySettings、SmsNotification
- 节点样式：自定义SVG渲染，圆角矩形、渐变条
- 连接约束：入口节点限制、多输出规则

**后端实现**（FastAPI）：
- `flow_controller.py` - CRUD操作
- `workflow_service.py` - MySQL存储
- `WorkflowTable`模型：id、name、type、status、draft(JSONB)

**JSON数据格式**：
```json
{
  "id": "workflow-uuid",
  "name": "工作流名称",
  "type": "schedule_once|schedule_repeat|event_...",
  "status": "draft|published|archived",
  "draft": {
    "id": "workflow-uuid",
    "name": "...",
    "description": "...",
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
            "entryCondition": {...},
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
  },
  "lock": false,
  "published_at": "...",
  "created_at": "...",
  "created_by": "...",
  "updated_at": "...",
  "updated_by": "..."
}
```

**关键缺失**：
- ❌ 无执行引擎
- ❌ 无实例管理
- ❌ 无执行日志
- ❌ 无事件触发机制

---

## 2. 技术选型与决策

### 2.1 前端技术选型

| 技术选型 | 选型结果 | 理由 |
|----------|----------|------|
| **画布框架** | LogicFlow (现有) | Bastion已使用，成熟稳定，Vue 3生态好 |
| **前端框架** | Vue 3 (现有) | Dynames.Api已有Vue 3前端，统一技术栈 |
| **状态管理** | Pinia (现有) | Bastion已实现，可直接复用 |
| **UI组件** | Element Plus (现有) | Dynames.Api已使用，无需新增依赖 |
| **国际化** | vue-i18n (现有) | Bastion已实现中英文支持 |

### 2.2 后端技术选型

| 技术组件 | 选型方案 | 理由 |
|----------|----------|------|
| **API框架** | FastAPI (现有) | Dynames.Api已使用，性能优秀，原生异步 |
| **数据库** | PostgreSQL (现有) | 业务数据存储，支持JSONB，与现有系统一致 |
| **分析库** | ClickHouse (现有) | 已集成，用于人群查询 |
| **执行模式** | 异步asyncio | 支持IO密集型任务，适合工作流执行 |
| **定时任务** | APScheduler (新增) | 轻量级，支持cron，比现有调度更灵活 |
| **事件总线** | Redis Pub/Sub (新增) | 支持实时事件触发，低延迟 |
| **任务队列** | Celery + Redis (新增) | 支持分布式执行、重试、延迟 |
| **缓存** | Redis (新增) | 存储执行上下文、变量、状态 |
| **ORM** | SQLAlchemy (现有) | Dynames.Api已使用asyncmy驱动 |

### 2.3 架构模式选型

| 模式 | 选择 | 理由 |
|--------|--------|------|
| **部署架构** | 微服务渐进式 | 不一次性重构，最小化风险 |
| **执行模式** | 插件化节点系统 | 参考Tracardi，支持扩展 |
| **触发模式** | 双触发（定时+事件） | 结合现有调度能力 + 新增事件驱动 |
| **数据流向** | 渐进式演进 | 新旧系统并存，逐步迁移 |

### 2.4 Tracardi vs 自研引擎对比

| 维度 | Tracardi | 自研引擎 | 决策 |
|--------|---------|---------|------|
| **成熟度** | 生产级 | 原型级 | 先参考Tracardi架构，后逐步定制 |
| **学习曲线** | 高 | 中 | 插件架构降低复杂度 |
| **前端技术** | React.js | Vue 3 | 保持Vue 3统一 |
| **复杂度** | 高 | 中 | 实现核心功能 |
| **定制化** | 难 | 易 | 纯性架构 |
| **性能** | 优秀 | 优秀 | Python async性能充足 |
| **结论** | **不直接使用** | **借鉴架构设计** |

---

## 3. 整体架构设计

### 3.1 集成后整体架构图

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                      前端层 (Vue 3 + LogicFlow)                    │
│  Dynames.Api现有组件 + Bastion画布组件 (复用)                │
├─────────────────────────────────────────────────────────────────────────────┤
│                      HTTP/REST API (FastAPI)                        │
│  /dynames/v1/*          - 现有API（保持不变）                │
│  /dynames/v1/workflow/*  - 新增工作流API                          │
└────────────────────────┬────────────────────────────────────────────────────────────┘
                     │
         ┌───────────┴──────────┐
         ▼                           ▼
┌──────────────────┐     ┌──────────────────────┐
│  Workflow       │     │ Existing Services     │
│  Manager       │     │   (复用)             │
│  (新增)        │     │                      │
│                │     │  - StrategyService      │
│  - 工作流生命周期管理 │     │  - AudienceService      │
│  - 验证与发布         │     │  - ContentService       │
│  - Strategy同步          │     │  - SMSService          │
│  - DAG构建            │     │  - WecomService         │
│  - 实例创建           │     │  - WxsubscribeService   │
│  - 触发器注册          │     │  - ScheduleService      │
└──────────┬───────┘     │                      │
           │             │
           ▼             │
  ┌──────────────────────┐
  │  Workflow           │
  │  Executor          │  ┌──────────────────────┐
  │  (新增)             │  │  Message Queue       │
  │                      │  │  (Celery+Redis)     │
  │  - DAG执行引擎      │  │  - 异步任务执行       │
  │  - 节点执行器        │  │  - 重试机制         │
  │  - 上下文管理        │  │  - 分布式支持       │
  └──────────┬───────────┘  │
             │             │
             ▼             ▼
  ┌──────────────────────────────┐     ┌──────────────────────┐     ┌──────────────────────┐
  │  Event Listener      │     │  Workflow Scheduler  │     │  Existing Services     │
  │  (新增)             │     │  (扩展现有)      │     │   (复用)             │
  │                      │     │                      │     │  - StrategyService      │
  │  - Redis Pub/Sub      │     │  - 定时触发         │     │  - AudienceService      │
  │  - 事件匹配          │     │  - 事件路由规则       │     │  - ContentService       │
  │  - 工作流触发        │     │  - Cron解析          │     │  - SMSService          │
  └──────────┬───────────┘     │  - APScheduler      │     │  - WecomService         │
             │             │     │  - 工作流注册        │     │  - WxsubscribeService   │
             ▼             ▼             ▼             │     └──────────────────────┘
  ┌──────────────────────────────┐     ┌──────────────────────┐     ┌──────────────────────┐
  │  Node Executors     │     │  State Store        │     │  Execution Log       │
  │  (新增)             │     │  (Redis)            │     │  (PostgreSQL)        │
  │                      │     │                      │     │                      │
  │  TriggerNode         │     │  - 执行状态          │     │  - WorkflowExecutionLog  │
  │  DelayNode           │     │  - 上下文数据        │     │  - WorkflowInstance     │
  │  SmsNode             │     │  - 变量存储          │     │  - 节点执行日志       │
  │  ConditionNode        │     │  - 锁定与信号          │     │  - 错误处理           │
  │  JoinNode            │     │                      │     │                      │
  │  WeComNode           │     │                      │     │                      │
  │  WxNode              │     │                      │     │                      │
  │  CouponNode          │     │                      │     │                      │
  └───────────────────────┘     └──────────────────────┘     └──────────────────────┘
```

### 3.2 核心组件职责

#### 3.2.1 Workflow Manager（工作流管理器）
**文件位置**：`Dynames.Enterprise.Api/services/workflow_manager.py`

**职责**：
- 工作流CRUD（创建、更新、删除、发布、归档）
- LogicFlow JSON转换为执行DAG
- 工作流验证（入口节点、循环检测、配置完整性）
- 与现有Strategy系统同步（向后兼容）
- 触发器注册（定时、事件）

**核心方法**：
```python
class WorkflowManager:
    async def create_workflow(workflow_input: WorkflowInput, tenant_id: str, user_id: int)
    async def update_workflow(workflow_id: str, workflow_input: WorkflowInput, tenant_id: str, user_id: int)
    async def publish_workflow(workflow_id: str, tenant_id: str, user_id: int)
    async def load_workflow(workflow_id: str) -> WorkflowDefinition
    async def validate_workflow(graph_data: dict) -> ValidationResult
    def _build_execution_dag(workflow: WorkflowDefinition) -> ExecutionDAG
    async def _sync_to_strategy(workflow_id: str, workflow: WorkflowDefinition, tenant_id: str, user_id: int)
```

#### 3.2.2 Workflow Executor（工作流执行器）
**文件位置**：`Dynames.Enterprise.Api/services/workflow_executor.py`

**职责**：
- DAG工作流执行（拓扑排序、层级并行）
- 节点执行器调用
- 执行上下文管理
- 执行日志记录
- 错误处理与重试

**执行流程**：
```
触发 → 加载工作流 → 创建实例 → 构建DAG → 层级执行 → 记录日志 → 更新状态
```

**核心算法**：
1. 拓扑排序（Kahn算法）- 构建执行顺序
2. 层级分组 - 识别可并行节点
3. 异步并发 - 同层节点使用`asyncio.gather`

```python
class WorkflowExecutor:
    def __init__(self):
        self.node_executors = self._register_node_executors()
    
    async def execute(workflow_id: str, trigger_context: dict) -> ExecutionResult
    async def execute_level_parallel(node_ids: List[str], ...) -> List[ExecutionResult]
    def _execute_node(node_id: str, workflow: WorkflowDefinition, context: ExecutionContext) -> ExecutionResult
    def _build_execution_dag(workflow: WorkflowDefinition) -> ExecutionDAG
```

#### 3.2.3 Workflow Scheduler（工作流调度器）
**文件位置**：`Dynames.Enterprise.Api/services/workflow_scheduler.py`

**职责**：
- 扩展现有ScheduleService
- APScheduler任务管理（注册、取消）
- Cron表达式解析
- 定时触发工作流

**实现方式**：
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

class WorkflowScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.scheduler.start()
    
    async def register_workflow(workflow_id: str, schedule_config: dict)
    async def unregister_workflow(workflow_id: str)
    def _parse_cron_expression(cron: str) -> dict
```

#### 3.2.4 Event Listener（事件监听器）
**文件位置**：`Dynames.Enterprise.Api/services/event_listener.py`

**职责**：
- Redis Pub/Sub监听
- 事件类型与属性匹配
- 创建工作流实例并触发执行

**实现方式**：
```python
import aioredis

class EventListener:
    async def start(self):
        await self.subscribe()
        asyncio.create_task(self._message_loop())
    
    async def subscribe(self):
        channels = ['user:*', 'behavior:*', 'custom:*']
        pubsub = await self.redis.pubsub().subscribe(*channels)
    
    async def _handle_event(self, message: dict)
        triggers = await self._find_matching_triggers(message)
        for trigger in triggers:
            await self.workflow_executor.execute(trigger.workflow_id, {...})
```

#### 3.2.5 Node Executors（节点执行器）
**文件位置**：`Dynames.Enterprise.Api/services/nodes/`

**插件架构**：
```python
from abc import ABC, abstractmethod

class NodeExecutor(ABC):
    @abstractmethod
    async def execute(self, node: WorkflowNode, input_data: dict, context: ExecutionContext) -> ExecutionResult:
        pass
    
    @abstractmethod
    def validate(self, node: WorkflowNode) -> bool:
        pass
```

**具体实现**：
```python
# TriggerNodeExecutor - 调用AudienceService、LabelService
# DelayNodeExecutor - asyncio.sleep
# SmsNodeExecutor - 调用SMSService
# WecomNodeExecutor - 调用WecomService
# WxNodeExecutor - 调用WxsubscribeService
# CouponNodeExecutor - 调用CouponService
# ConditionNodeExecutor - 条件表达式引擎
# JoinNodeExecutor - 汇聚节点
```

---

## 4. 数据模型设计

### 4.1 新增数据库表（PostgreSQL）

#### 4.1.1 Workflow表
```sql
CREATE TABLE public."Workflow" (
    "Id" BIGSERIAL PRIMARY KEY,
    "TenantId" VARCHAR(100) NOT NULL,
    "WorkflowId" VARCHAR(40) NOT NULL UNIQUE,
    "WorkflowName" VARCHAR(255) NOT NULL,
    "Description" TEXT,
    "GraphData" JSONB NOT NULL,
    "WorkflowType" VARCHAR(50) NOT NULL,
    "StartDate" TIMESTAMP,
    "EndDate" TIMESTAMP,
    "TimeZone" VARCHAR(50) DEFAULT 'UTC',
    "Status" VARCHAR(20) NOT NULL DEFAULT 'draft',
    "PublishedAt" TIMESTAMP,
    "LinkedStrategyId" BIGINT,
    "CreatedBy" BIGINT,
    "UpdatedBy" BIGINT,
    "CreatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    "UpdatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_tenant ON public."Workflow"("TenantId");
CREATE INDEX idx_workflow_status ON public."Workflow"("Status");
CREATE INDEX idx_workflow_strategy ON public."Workflow"("LinkedStrategyId");
```

#### 4.1.2 WorkflowInstance表
```sql
CREATE TABLE public."WorkflowInstance" (
    "Id" BIGSERIAL PRIMARY KEY,
    "TenantId" VARCHAR(100) NOT NULL,
    "WorkflowId" VARCHAR(40) NOT NULL,
    "WorkflowName" VARCHAR(255),
    "TriggerType" VARCHAR(20) NOT NULL,
    "TriggerContext" JSONB,
    "EventId" VARCHAR(40),
    "ProfileId" VARCHAR(40),
    "UserId" BIGINT,
    "Status" VARCHAR(20) NOT NULL DEFAULT 'running',
    "CurrentNodeId" VARCHAR(40),
    "TotalNodes" INT DEFAULT 0,
    "ExecutedNodes" INT DEFAULT 0,
    "FailedNodes" INT DEFAULT 0,
    "StartedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    "CompletedAt" TIMESTAMPTZ,
    "DurationMs" BIGINT,
    "CreatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY ("WorkflowId") REFERENCES public."Workflow"("WorkflowId") ON DELETE CASCADE
);

CREATE INDEX idx_wfi_workflow ON public."WorkflowInstance"("WorkflowId");
CREATE INDEX idx_wfi_tenant ON public."WorkflowInstance"("TenantId");
CREATE INDEX idx_wfi_status ON public."WorkflowInstance"("Status");
CREATE INDEX idx_wfi_started ON public."WorkflowInstance"("StartedAt");
CREATE INDEX idx_wfi_user ON public."WorkflowInstance"("UserId");
```

#### 4.1.3 WorkflowExecutionLog表
```sql
CREATE TABLE public."WorkflowExecutionLog" (
    "Id" BIGSERIAL PRIMARY KEY,
    "TenantId" VARCHAR(100) NOT NULL,
    "InstanceId" BIGINT NOT NULL,
    "WorkflowId" VARCHAR(40) NOT NULL,
    "NodeId" VARCHAR(40) NOT NULL,
    "NodeType" VARCHAR(50),
    "NodeName" VARCHAR(255),
    "Status" VARCHAR(20) NOT NULL,
    "InputData" JSONB,
    "OutputData" JSONB,
    "ErrorMessage" TEXT,
    "ErrorTrace" TEXT,
    "RetryCount" INT DEFAULT 0,
    "DurationMs" INT,
    "SequenceNumber" INT,
    "StartedAt" TIMESTAMPTZ,
    "CompletedAt" TIMESTAMPTZ,
    "CreatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY ("InstanceId") REFERENCES public."WorkflowInstance"("Id") ON DELETE CASCADE
);

CREATE INDEX idx_wel_instance ON public."WorkflowExecutionLog"("InstanceId");
CREATE INDEX idx_wel_workflow ON public."WorkflowExecutionLog"("WorkflowId");
CREATE INDEX idx_wel_node ON public."WorkflowExecutionLog"("NodeId");
CREATE INDEX idx_wel_started ON public."WorkflowExecutionLog"("StartedAt");
CREATE INDEX idx_wel_status ON public."WorkflowExecutionLog"("Status");
```

#### 4.1.4 WorkflowTrigger表
```sql
CREATE TABLE public."WorkflowTrigger" (
    "Id" BIGSERIAL PRIMARY KEY,
    "TenantId" VARCHAR(100) NOT NULL,
    "WorkflowId" VARCHAR(40) NOT NULL,
    "TriggerType" VARCHAR(20) NOT NULL,
    "ScheduleConfig" JSONB,
    "EventConfig" JSONB,
    "Enabled" BOOLEAN DEFAULT TRUE,
    "NextTriggerTime" TIMESTAMP,
    "CreatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    "UpdatedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY ("WorkflowId") REFERENCES public."Workflow"("WorkflowId") ON DELETE CASCADE,
    UNIQUE ("WorkflowId", "TriggerType")
);

CREATE INDEX idx_wt_workflow ON public."WorkflowTrigger"("WorkflowId");
CREATE INDEX idx_wt_tenant ON public."WorkflowTrigger"("TenantId");
CREATE INDEX idx_wt_enabled ON public."WorkflowTrigger"("Enabled");
```

### 4.2 领域模型

```python
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime

@dataclass
class WorkflowDefinition:
    id: str
    tenant_id: str
    name: str
    description: str
    type: str
    status: str
    nodes: List['WorkflowNode']
    edges: List['WorkflowEdge']
    start_node_ids: List[str]
    created_at: datetime
    updated_at: datetime
    linked_strategy_id: Optional[int] = None
    
    def get_node(self, node_id: str) -> Optional['WorkflowNode']:
        return next((node for node in self.nodes if node.id == node_id), None)
    
    def get_outgoing_edges(self, node_id: str) -> List['WorkflowEdge']:
        return [edge for edge in self.edges if edge.source == node_id]
    
    def get_incoming_edges(self, node_id: str) -> List['WorkflowEdge']:
        return [edge for edge in self.edges if edge.target == node_id]

@dataclass
class WorkflowNode:
    id: str
    type: str
    name: str
    x: int
    y: int
    properties: dict
    inputs: List[str]
    outputs: List[str]

@dataclass
class WorkflowEdge:
    id: str
    source: str
    target: str
    source_port: str
    target_port: str
    type: str

@dataclass
class ExecutionContext:
    instance_id: int
    workflow_id: str
    tenant_id: str
    trigger_type: str
    trigger_context: dict
    user_id: Optional[int] = None
    profile_id: Optional[str] = None
    variables: Dict[str, Any] = None
    node_results: Dict[str, Dict] = None
    paused: bool = False
    stopped: bool = False

@dataclass
class ExecutionResult:
    success: bool
    node_id: Optional[str] = None
    output_port: Optional[str] = None
    data: Any = None
    error: Optional[Exception] = None
    duration: float = 0
    metadata: Dict[str, Any] = None

@dataclass
class ExecutionDAG:
    sorted_nodes: List[str]
    levels: List[List[str]]
    adjacency: Dict[str, List[str]]
```

---

## 5. API接口设计

### 5.1 新增API路由

**基础路径**：`/dynames/v1/workflow/`

| 方法 | 路径 | 功能 | 请求体 | 返回体 |
|------|--------|------|---------|---------|
| POST | /create | 创建工作流 | WorkflowInput | Workflow |
| PUT | /{id}/update | 更新工作流 | WorkflowInput | Workflow |
| GET | /{id} | 获取工作流详情 | - | Workflow |
| GET | /list | 工作流列表（分页） | Query参数 | PageResult |
| DELETE | /{id} | 删除工作流 | - | Success |
| POST | /{id}/publish | 发布工作流 | - | Workflow |
| POST | /{id}/archive | 归档工作流 | - | Workflow |
| POST | /{id}/trigger | 手动触发 | TriggerInput | ExecutionResult |
| GET | /{id}/instances | 实例列表 | Query参数 | PageResult |
| GET | /{id}/instances/{instance_id} | 实例详情 | - | WorkflowInstance |
| GET | /{id}/logs | 执行日志 | Query参数 | PageResult |

### 5.2 请求/响应模型

```python
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class WorkflowInput(BaseModel):
    id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    graph_data: Dict = Field(...)
    type: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    timezone: Optional[str] = "UTC"
    tags: Optional[List[str]] = None

class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    type: str
    status: str
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime]
    graph_data: Dict

class TriggerInput(BaseModel):
    trigger_type: str  # schedule/event/manual
    event_data: Optional[Dict] = None
    profile_id: Optional[str] = None
    variables: Optional[Dict] = None

class PageResult(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[Any]
```

### 5.3 向后兼容策略

```python
class WorkflowManager:
    async def _sync_to_strategy(self, workflow: WorkflowDefinition, tenant_id: str, user_id: int):
        # 将工作流转换为StrategyInput
        strategy_input = StrategyInput(
            strategy_name=workflow.name,
            strategy_id=workflow.id,  # 使用workflow_id作为strategy_id
            strategy_type_id=self._map_workflow_type(workflow.type),
            expiry_start_date=workflow.start_date,
            expiry_end_date=workflow.end_date,
            segment_id=self._extract_segment_id(workflow),
            schedule_type=self._extract_schedule_type(workflow),
            schedule_value=self._extract_schedule_value(workflow),
            status=1,  # 启用
            time_zone=workflow.timezone or 'UTC',
            strategy_action_list=self._convert_nodes_to_actions(workflow)
        )
        
        # 创建或更新Strategy
        existing_strategy = await self.strategy_service.get_by_strategy_id(tenant_id, workflow.id)
        if existing_strategy:
            strategy_input.id = existing_strategy.Id
            await self.strategy_service.update_strategy(strategy_input, tenant_id, user_id, workflow.id)
        else:
            await self.strategy_service.create_strategy(strategy_input, tenant_id, user_id, 0)
```

---

## 6. 实施路径（分阶段）

### 阶段1：基础准备（1-2周）
**目标**：搭建基础设施，完成数据库设计

#### 任务清单
- [ ] 数据库迁移脚本编写（4张新表）
- [ ] Redis配置与连接测试
- [ ] Celery Worker配置
- [ ] APScheduler集成配置
- [ ] 依赖安装（celery、redis、apscheduler）

#### 交付物
- 数据库迁移SQL文件
- Redis连接配置示例
- Celery配置示例
- 部署文档

### 阶段2：后端核心开发（3-4周）
**目标**：实现工作流管理、执行引擎、触发器

#### 任务清单
- [ ] WorkflowManager实现（CRUD、验证、Strategy同步）
- [ ] WorkflowExecutor实现（DAG执行、节点调用）
- [ ] WorkflowScheduler实现（APScheduler集成）
- [ ] EventListener实现（Redis Pub/Sub）
- [ ] 基础节点执行器（TriggerNode、DelayNode、SmsNode）
- [ ] 领域模型定义
- [ ] API路由与控制器实现
- [ ] 单元测试（核心逻辑）

#### 交付物
- 核心服务代码（5个服务模块）
- API路由（workflow_router.py）
- 数据库模型（entities + inputs）
- 单元测试代码
- API文档（自动生成Swagger）

### 阶段3：节点系统扩展（2-3周）
**目标**：实现完整节点类型，支持更多业务场景

#### 任务清单
- [ ] ConditionNodeExecutor（条件分支）
- [ ] JoinNodeExecutor（汇聚节点）
- [ ] WeComNodeExecutor（企微通知）
- [ ] WxNodeExecutor（微信通知）
- [ ] CouponNodeExecutor（优惠券发放）
- [ ] EmailNodeExecutor（邮件发送）
- [ ] 节点配置验证器统一
- [ ] 节点执行异常处理
- [ ] 重试机制实现

#### 交付物
- 节点执行器代码（7个）
- 节点配置UI组件（可选）
- 节点测试套件
- 重试配置模型

### 阶段4：前端集成（2-3周）
**目标**：集成LogicFlow画布到Dynames.Api前端

#### 任务清单
- [ ] 复用Bastion的LogicFlow组件
- [ ] 适配Vue 3项目结构（路径调整）
- [ ] 集成到现有路由系统
- [ ] API接口对接
- [ ] 国际化词条扩展
- [ ] 节点面板样式适配

#### 交付物
- 工作流列表页面（WorkflowList.vue）
- 工作流设计器页面（FlowDesigner.vue）- 复用Bastion组件
- 节点配置抽屉组件（复用Bastion）
- API封装（api/workflow.js）
- 国际化文件更新（zh-cn.json, en.json）

### 阶段5：测试与部署（1-2周）
**目标**：集成测试、生产部署

#### 任务清单
- [ ] 单元测试完善（覆盖核心逻辑）
- [ ] 集成测试（前后端联调）
- [ ] 性能测试（并发执行、大规模工作流）
- [ ] 错误场景测试（节点失败、超时、重试）
- [ ] Docker镜像构建
- [ ] K8s部署配置
- [ ] 监控配置（日志、指标、告警）

#### 交付物
- 测试报告（单元测试、集成测试、性能测试）
- Docker镜像与Dockerfile
- K8s manifests部署文件
- 监控配置文件（Prometheus + Grafana）
- 部署文档

### 阶段6：监控与优化（持续）
**目标**：完善可观测性，性能调优

#### 任务清单
- [ ] 执行日志查询API
- [ ] 实例监控看板
- [ ] 错误告警规则配置
- [ ] 性能指标采集（执行时长、节点成功率）
- [ ] Celery任务队列监控
- [ ] Redis缓存监控

#### 交付物
- 监控看板页面
- 告警规则管理界面
- 性能分析报表
- 优化建议文档

---

## 7. 关键技术决策说明

### 7.1 为什么选择APScheduler而不是继续使用ScheduleService

**现状**：Dynames.Enterprise.Workflow使用自定义SchedulerManager
**决策**：引入APScheduler作为工作流调度器

**理由**：
1. ✅ 标准化：APScheduler是Python生态的定时任务标准，文档完善
2. ✅ 灵活性：支持cron表达式、日期触发、间隔触发
3. ✅ 可靠性：支持任务持久化、错误恢复、分布式执行
4. ✅ 集成简单：与FastAPI集成良好，异步支持完善

**与ScheduleService共存**：
- ScheduleService继续用于策略级别调度（StrategyAction生成ScheduleInstance）
- APScheduler用于工作流级别调度（WorkflowTrigger生成定时任务）

### 7.2 为什么选择Redis而不是继续使用PostgreSQL作为状态存储

**决策**：引入Redis作为工作流执行状态和上下文存储

**理由**：
1. ✅ 性能：内存存储，读写速度远超PostgreSQL
2. ✅ 分布式：天然支持分布式部署
3. ✅ 过期策略：支持TTL，自动清理过期数据
4. ✅ 发布订阅：Pub/Sub机制适合事件驱动架构
5. ✅ 锁支持：分布式锁，防止并发问题

**存储策略**：
- 执行上下文：Redis，TTL=24小时
- 节点结果：Redis，TTL=7天（支持日志查询）
- 实例状态：PostgreSQL（持久化）
- 执行日志：PostgreSQL（永久存储）

### 7.3 为什么选择Celery而不是直接使用asyncio

**决策**：引入Celery作为分布式任务队列

**理由**：
1. ✅ 可靠性：支持任务持久化、Worker崩溃恢复
2. ✅ 扩展性：可横向扩展Worker数量
3. ✅ 重试机制：内置重试、指数退避
4. ✅ 监控：Flower监控工具支持完善
5. ✅ 优先级：支持任务优先级队列

**使用场景**：
- 异步节点执行（短信发送、邮件发送）
- 延时节点（Celery countdown）
- 大规模并行节点执行

### 7.4 为什么不完全使用Tracardi而是借鉴架构

**研究结论**：
- Tracardi使用React.js前端，与现有Vue 3技术栈不兼容
- Tracardi过于复杂，包含大量CDP功能（Profile管理、实时事件跟踪等）
- 直接使用会导致过度工程，学习曲线陡峭

**借鉴内容**：
1. ✅ 插件架构：NodeExecutor基类 + 生命周期方法
2. ✅ 内部状态管理：event/profile/session + 点号访问
3. ✅ 输入/输出端口：多输出支持条件分支
4. ✅ 配置Schema：表单UI定义
5. ✅ 事件驱动：六步处理流水线

---

## 8. 风险评估与缓解措施

### 8.1 技术风险

| 风险 | 等级 | 影响 | 缓解措施 |
|--------|--------|------|----------|
| **DAG执行复杂度** | 中 | 并发竞态、死锁 | 使用Redis分布式锁、原子操作 |
| **Celery学习成本** | 低 | 团队熟悉成本 | 提供文档、培训 |
| **Redis单点故障** | 中 | 状态丢失 | 使用Redis Sentinel或Cluster |
| **异步任务积压** | 中 | 执行延迟 | 监控队列长度、动态扩容 |
| **LogicFlow兼容性** | 低 | 节点渲染问题 | 充分测试、降级方案 |

### 8.2 业务风险

| 风险 | 等级 | 影响 | 缓解措施 |
|--------|--------|------|----------|
| **新旧系统并存** | 中 | 数据一致性 | Strategy同步机制、数据校验 |
| **执行性能** | 中 | 大规模并发 | 节点执行超时、限流 |
| **错误处理** | 中 | 节点失败影响全局 | 完善重试、异常捕获、日志记录 |

### 8.3 部署风险

| 风险 | 等级 | 影响 | 缓解措施 |
|--------|--------|------|----------|
| **服务更新中断** | 中 | 执行中断 | 灰度发布、回滚预案 |
| **数据库迁移** | 中 | 数据丢失 | 备份、分步迁移、验证 |

---

## 9. 成功标准

### 阶段级验收标准

**阶段1：基础准备**
- [ ] 数据库迁移脚本通过审核
- [ ] Redis连接成功，可读写测试
- [ ] Celery Worker可正常启动消费任务
- [ ] 基础依赖安装无错误

**阶段2：后端核心开发**
- [ ] 工作流CRUD接口测试通过
- [ ] 简单工作流可完整执行并产生日志
- [ ] 定时触发可正常创建工作流实例
- [ ] 单元测试覆盖率达到80%+
- [ ] API文档自动生成，可通过Swagger测试

**阶段3：节点系统扩展**
- [ ] 所有节点类型可正常执行
- [ ] 条件节点支持复杂表达式
- [ ] 汇聚节点支持多路输入
- [ ] 重试机制按配置工作正常
- [ ] 节点配置验证完善

**阶段4：前端集成**
- [ ] 工作流画布可正常拖拽、连接节点
- [ ] 画布数据可正确保存和加载
- [ ] 工作流可成功发布
- [ ] 国际化词条正确显示
- [ ] 路由跳转正常

**阶段5：测试与部署**
- [ ] 集成测试通过，前后端数据一致
- [ ] 性能测试：100个并发节点执行在10秒内完成
- [ ] 错误场景测试覆盖：超时、失败、重试
- [ ] Docker镜像构建成功
- [ ] 生产部署成功，服务健康检查通过
- [ ] 监控配置完成，基础指标可查看

**阶段6：监控与优化**
- [ ] 执行日志查询接口响应<1秒（1000条记录内）
- [ ] 实例监控看板显示实时状态
- [ ] 错误告警规则可正常触发（邮件/企微）
- [ ] 性能指标采集正常，可生成报表
- [ ] Celery队列监控正常

---

## 10. 关键技术术语表

| 术语 | 英文 | 定义 |
|--------|--------|------|
| **工作流** | Workflow | 由节点和边组成的DAG图，定义营销自动化流程 |
| **节点** | Node | 工作流的基本执行单元，如触发器、延时、动作等 |
| **边** | Edge | 节点之间的连接，定义数据流向 |
| **触发器** | Trigger | 启动工作流的机制，分为定时触发和事件触发 |
| **实例** | Instance | 工作流的一次执行记录，包含状态、上下文、日志 |
| **执行日志** | Execution Log | 节点级别的执行记录，包含输入、输出、耗时、错误 |
| **DAG** | Directed Acyclic Graph | 有向无环图，用于表示工作流的执行依赖关系 |
| **拓扑排序** | Topological Sort | DAG的节点排序算法，确定执行顺序 |
| **层级并行** | Level-based Parallel | 按依赖层级分组，同层节点可并行执行 |
| **Redis Pub/Sub** | Redis发布订阅 | Redis的消息发布订阅模式，用于事件驱动架构 |
| **Celery** | Celery Task Queue | 分布式任务队列，支持异步执行和重试 |
| **APScheduler** | APScheduler | Python的定时任务调度库 |
| **LogicFlow** | LogicFlow | 流程图编辑器框架，用于可视化工作流设计 |
| **Plugin Architecture** | 插件架构 | 通过基类定义接口，支持动态扩展的架构模式 |

---

## 附录：参考资料

### A. 关键文件路径

**Dynames.Enterprise.Api项目结构**：
```
Dynames.Enterprise.Api/
├── app_main.py                    # FastAPI入口
├── routers/
│   ├── strategy_router.py          # 策略管理API
│   └── workflow_router.py         # 新增：工作流管理API
├── services/
│   ├── strategy_service.py          # 策略服务
│   ├── audience_service.py          # 人群服务
│   ├── schedule_service.py          # 调度服务
│   └── workflow_manager.py         # 新增：工作流管理器
├── models/
│   ├── entity/
│   │   ├── strategy/
│   │   │   ├── strategy_entity.py
│   │   │   └── strategy_action_entity.py
│   │   └── user_segment.py
│   └── input/
│       └── workflow_input.py      # 新增：工作流输入模型
├── lib/
│   ├── db/
│   │   ├── pg_orm.py
│   │   └── clickhouse_orm.py
│   └── config.py
└── requirements.txt
```

**Bastion项目结构**：
```
Bastion/
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   └── FlowDesigner.vue      # 工作流画布设计器
│   │   ├── utils/
│   │   │   └── logicflow-nodes.js     # LogicFlow节点定义
│   │   └── components/
│   │       ├── EntryConditionConfig.vue
│   │       ├── DelaySettingsConfig.vue
│   │       └── SmsNotificationConfig.vue
│   ├── api/
│   │   └── flow.js                  # 工作流API封装
│   └── package.json
└── backend/
    ├── app/
    │   ├── api/
    │   │   └── flow_controller.py         # 工作流控制器
    │   └── service/
    │       ├── domain/
    │       │   ├── flow.py
    │       └── flow_draft.py
    │       ├── storage/
    │       │   ├── mysql/
    │       │   │   ├── service/
    │       │   │   │   └── workflow_service.py
    │       │   │   ├── schema/
    │       │   │   │   └── table.py
    │       │   │   └── mapping/
    │       │   │       └── workflow_mapping.py
    │       │   └── utils/
    │       │           └── select_result.py
    │       └── util/
    │           ├── date.py
    │           └── log_util.py
    └── requirements.txt
```

**Tracardi参考项目**（外部）：
```
tracardi/                   # Tracardi核心引擎
tracardi-api/               # Tracardi API层
tracardi-gui/              # Tracardi React前端
```

### B. 数据库迁移顺序

```
迁移步骤：
1. Workflow表
2. WorkflowInstance表
3. WorkflowExecutionLog表
4. WorkflowTrigger表
5. Redis配置与初始化
6. Celery配置与Worker启动
7. Celery Beat配置（定时任务）
```

### C. 环境变量配置示例

```bash
# Redis配置
export REDIS_URL=redis://localhost:6379/0
export REDIS_DB=0

# PostgreSQL配置
export DATABASE_URL=postgresql://user:password@localhost:5432/dynames

# Celery配置
export CELERY_BROKER_URL=redis://localhost:6379/1
export CELERY_RESULT_BACKEND=redis://localhost:6379/1

# 应用配置
export APP_ENV=production
export LOG_LEVEL=INFO
```

---

> **文档维护说明**
> 本文档为Dynames.Enterprise.Api集成Bastion工作流画布的综合技术方案。
> 基于对四个项目的深度研究，提供了完整的架构设计、实施路径和风险缓解措施。
> 
> **文档版本历史**：
> - v1.0 (2026-01-23) - 初始版本，基于dynames-workflow-integration-solution.md
> - v2.0 (2026-01-23) - 整合版，补充Tracardi/Backend/Bastion三项目研究结论

