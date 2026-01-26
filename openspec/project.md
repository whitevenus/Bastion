# 项目上下文

## 项目目标

Bastion 是一个营销自动化平台（Marketing Automation，MA），旨在帮助企业自动化营销工作流，实现精准的客户触达和转化。平台提供可视化工作流画布设计器，用于创建营销自动化流程，并自动执行这些工作流。

### 项目结构

这是一个 monorepo，包含：

- **Bastion（新项目）** - 现代架构，旧系统将迁移到此
  - `frontend/` - Vue 3 + Vite + LogicFlow 工作流设计器
  - `backend/` - FastAPI REST API + SQLAlchemy
  - `openspec/` - OpenSpec 规范驱动开发工作流

- **旧项目（待迁移）**：
  - `Dynames.Enterprise.Api` - C#/.NET Core 生产级 MA 平台，包含策略/人群/内容管理、调度和多通道支持（短信、微信、企微、邮件、优惠券）
  - `Dynames.Enterprise.Vue` - Vue 2 前端（旧版）
  - `Dynames.Enterprise.Workflow` - 基于 Strategy 的简单工作流执行引擎，支持调度和推送

- **参考项目**：
  - `tracardi/` 和 `tracardi-api/` - 开源 CDP 解决方案，包含完整工作流系统，React.js 前端 + FastAPI 后端 + 微服务架构

### 当前状态

Bastion 已实现：
- ✅ 完整的 Vue 3 + LogicFlow 可视化画布设计器
- ✅ 数据库存储工作流定义（当前为 MySQL，将重构为 PostgreSQL）
- ✅ 3 种基础节点类型（进入设置、延时设置、短信通知）
- ✅ 工作流的增删改查和发布/归档流程

缺失的核心功能：
- ❌ 工作流执行引擎
- ❌ 触发机制（定时触发、事件触发）
- ❌ 节点执行逻辑
- ❌ 工作流实例管理
- ❌ 执行日志和监控

### 迁移策略

项目旨在将旧版 Dynames.Enterprise.Api 功能迁移到 Bastion 的后端/前端，同时保持干净的架构并添加工作流画布能力。需要从旧系统迁移的核心能力：

1. **策略管理** - 多租户营销策略 CRUD，支持 Excel 导入/导出、智能短信策略
2. **人群管理** - 动态分群、SQL 标签、第三方同步
3. **内容管理** - 短信模板、微信模板、优惠券管理
4. **多通道支持** - 短信、微信、企微、邮件、小程序、优惠券
5. **调度系统** - 时区感知调度、单次/重复执行
6. **推送执行** - ClickHouse 成员查询、批量发送（1000人/批）、实例状态管理

迁移将遵循 `AGENTS.md` 中定义的现有代码风格和模式。

## 技术栈

### 前端（Vue 3）
- **框架**：Vue 3（Composition API + `<script setup>`）
- **构建工具**：Vite
- **画布框架**：LogicFlow (@logicflow/core, @logicflow/extension)
- **UI 组件**：Element Plus
- **状态管理**：Pinia
- **路由**：Vue Router（Web History 模式）
- **国际化**：vue-i18n
- **HTTP 客户端**：Axios

### 后端（FastAPI）
- **框架**：FastAPI（原生异步支持）
- **ORM**：SQLAlchemy 2.0+（asyncpg 驱动用于 PostgreSQL，clickhouse-connect 用于 ClickHouse）
- **数据库**：
  - **PostgreSQL**（主数据库，业务数据存储）
  - **ClickHouse**（分析数据库，用于用户标签、分群、转化效果等）
- **服务器**：Uvicorn
- **验证**：Pydantic
- **日志**：loguru

### 计划扩展
- **定时任务**：APScheduler（cron 支持）
- **事件总线**：Redis Pub/Sub（用于事件驱动触发）
- **任务队列**：Celery + Redis（分布式异步执行）
- **状态存储**：Redis（执行上下文、变量、状态，支持 TTL）
- **缓存**：Redis（性能优化）

## 项目规范

### 代码风格

#### 前端（Vue 3）

**文件命名**：
- 组件：`PascalCase.vue`（例如 `NodeConfigDrawer.vue`）
- 工具文件：`camelCase.js`（例如 `request.js`、`logicflow-nodes.js`）
- 视图：`PascalCase.vue`（例如 `FlowDesigner.vue`、`FlowList.vue`）

**导入**：
```javascript
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import EntryConditionConfig from '@/components/EntryConditionConfig.vue'
import { useFlowStore } from '@/stores/flowStore'
```
- 按组导入：外部库 → 内部模块 → 组件
- 路径别名 `@/` 指向 `frontend/src/`

**组件结构**：
- 使用 Composition API 和 `<script setup>` 语法
- 用 `ref()` 定义响应式状态，用 `computed()` 定义派生状态
- 生命周期钩子：`onMounted()`、`onBeforeUnmount()`
- 事件处理器前缀为 `handle`（例如 `handleSave`、`handleDelete`）

**状态管理**：
- 在 `frontend/src/stores/` 中使用 Pinia stores
- Store 模式：使用 `defineStore()` 定义，返回 refs + actions
- Actions 作为普通函数（例如 `setWorkflowId()`、`reset()`）

**样式**：
- **禁止**：不要使用 Tailwind CSS 或原子类 CSS 库
- 使用 Element Plus 内置组件 + CSS 变量 + 纯 SCSS
- 主色调：`#D46910`（橙红色，与旧系统 Dynames.Enterprise.Vue 保持一致）
- 使用 `<style scoped lang="scss">` 作用域样式
- 深度选择器：`:deep(.el-component)`

**API 请求**：
- 使用 `frontend/src/utils/request.js` 中的 Axios 实例
- 响应格式：`{ code, msg, data, success, time }`
- 错误处理通过拦截器（自动显示 ElMessage）
- API 前缀：`/api/v1`

**错误处理**：
- HTTP 错误由 Axios 拦截器捕获（显示 ElMessage）
- 业务逻辑错误：用 try/catch 包裹，使用 `ElMessage.error()`
- 不要静默抑制错误

**画布/工作流数据格式**：
LogicFlow 节点遵循 Tracardi/MA 工业标准：
```json
{
  "id": "node_id",
  "type": "flowNode",
  "data": {
    "spec": { "init": {}, "form": {} },
    "metadata": { "name": "...", "icon": "..." }
  }
}
```

**主题色使用示例**：
```scss
// 在组件样式中使用主题色
.button-primary {
  background-color: #D46910;  // 主色调（橙红色）
  border-color: #D46910;
  color: #fff;
}

.text-primary {
  color: #D46910;
}

// 使用 CSS 变量（推荐）
:root {
  --main-color: #D46910;
}

.component {
  color: var(--main-color);
  background-color: var(--main-color);
}
```

#### 后端（FastAPI/Python）

**文件命名**：
- 所有文件使用 snake_case（例如 `flow_controller.py`、`workflow_service.py`）
- 控制器：`*_controller.py`（例如 `flow_controller.py`）
- 服务：`*_service.py`（例如 `workflow_service.py`）
- 领域模型：`domain/model_name.py`

**导入**：
```python
from typing import Optional, List
from fastapi import APIRouter, HTTPException
from uuid import uuid4

# 本地导入分组在一起
from app.service.domain.flow import FlowRecord
from app.service.storage.pgsql.service.workflow_service import WorkflowService
from app.utils.response_util import ResponseUtil
from app.utils.log_util import get_logger
```

**Linter**：Ruff
- 行长度：120 字符
- 目标 Python：3.10（代码库使用 3.12）
- 启用规则：pycodestyle (E)、Pyflakes (F)

**架构**：
- 控制器位于 `app/api/`：处理 HTTP 请求/响应
- 服务位于 `app/service/`：业务逻辑层
- 领域模型位于 `app/service/domain/`：数据结构（Pydantic）
- 存储层位于 `app/service/storage/`：数据库操作（SQLAlchemy）
- 工具位于 `app/utils/`：辅助函数

**响应格式**：
使用 `ResponseUtil` 类进行标准化响应：
```python
from app.utils.response_util import ResponseUtil

# 成功
return ResponseUtil.success(msg="操作成功", data={"id": flow_id})

# 失败
return ResponseUtil.failure(msg="操作失败")

# 自定义错误
raise HTTPException(status_code=404, detail="流程不存在")
```

**错误处理**：
- 使用 `HTTPException` 表示 API 错误和状态码
- 自定义异常位于 `app/exceptions/exception.py`
- 使用 `logger = get_logger(__name__)` 记录错误

**数据库**：
- SQLAlchemy 异步模式
- 服务使用 async/await
- 连接池通过 asyncpg 驱动（PostgreSQL）和 clickhouse-connect（ClickHouse）

### 架构模式

#### 前端架构
```
┌─────────────────────────────────────────────────────────┐
│                 Vue 3 + Vite                        │
├─────────────────────────────────────────────────────────┤
│  Components        - 可复用 UI 组件             │
│  Views            - 页面级组件                   │
│  Stores           - Pinia 状态管理                │
│  Router           - Vue Router 路由                │
│  API              - Axios HTTP 客户端             │
│  Utils            - 辅助函数                     │
└─────────────────────────────────────────────────────────┘
```

#### 后端架构
```
┌─────────────────────────────────────────────────────────┐
│              FastAPI + SQLAlchemy                   │
├─────────────────────────────────────────────────────────┤
│  Controllers       - HTTP 请求/响应处理          │
│  Services         - 业务逻辑层                     │
│  Domain Models    - Pydantic 数据结构              │
│  Storage Layer    - 数据库操作 (SQLAlchemy)         │
│  - PGSQL Layer    - PostgreSQL 操作             │
│  - ClickHouse Layer - ClickHouse 操作           │
│  Utils            - 辅助函数                     │
│  Config           - 环境配置                     │
└─────────────────────────────────────────────────────────┘
```

#### 数据流模式
- **前端**：Component → Store → API → Response
- **后端**：Request → Controller → Service → Storage → Database
- **数据库**：Service → ORM → PostgreSQL/ClickHouse (async)

### 测试策略

**当前状态**：未配置自动化测试套件
- 通过 API 文档手动测试：`http://localhost:8000/docs`
- 通过前端 UI 手动测试：`http://localhost:3000`

**未来计划**：
- 服务层单元测试（pytest + pytest-asyncio）
- API 端点集成测试
- 前端工作流 E2E 测试

### Git 工作流

未明确定义。建议：
- 每个功能/任务一个分支：`feature/workflow-execution`、`fix/api-auth`
- 合并前进行 Pull Request 审查
- 提交信息：Conventional Commits 格式

### 命名规范

**前端**：
- 组件：PascalCase（`MyComponent`）
- 变量/函数：camelCase（`myFunction`、`myVariable`）
- 常量：UPPER_SNAKE_CASE（`API_TIMEOUT`）
- 文件：工具文件用 camelCase，组件用 PascalCase

**后端**：
- 函数/变量：snake_case（`my_function`、`my_variable`）
- 类：PascalCase（`MyClass`）
- 常量：UPPER_SNAKE_CASE（`MAX_RETRIES`）
- 文件：snake_case（`my_module.py`）

### 国际化

前端通过 vue-i18n 支持 i18n：
- 在模板中使用 `$t('key.path')`
- 在 script setup 中导入 `useI18n()`：`const { t } = useI18n()`
- 语言环境文件位于 `frontend/src/i18n/locales/`（zh-cn.json、en.json）

## 领域上下文

### 营销自动化（MA）核心概念

**工作流**：由节点和边组成的有向无环图（DAG），定义营销自动化流程。

**节点**：工作流的基本执行单元，例如触发器、延时、动作、条件等。

**边**：节点之间的连接，定义数据流方向。

**触发器**：启动工作流执行的机制：
- **定时触发**：基于时间的一次性或重复执行（cron 表达式）
- **事件触发**：由用户事件（注册、登录、购买）或行为事件（页面浏览、点击）触发

**实例**：工作流的一次执行记录，包含状态、上下文和日志。

**执行日志**：节点级别的执行记录，包括输入、输出、持续时间、错误。

**DAG（有向无环图）**：具有有向边且无环路的图，用于表示工作流执行依赖关系。

**拓扑排序**：对 DAG 中的节点进行排序以确定执行顺序的算法。

**层级并行执行**：按依赖层级对节点进行分组 - 同层的节点可以并行执行。

### 旧系统架构

Dynames.Enterprise.Api 系统使用：
- **前端**：Vue 2 + Element UI
- **后端**：ASP.NET Core C#
- **数据库**：PostgreSQL（业务数据）+ ClickHouse（分析、用户标签、分群、转化效果）
- **执行引擎**：基于 Strategy 的简单线性执行，使用 APScheduler 进行调度
- **多通道**：短信、微信、企微、邮件、小程序、优惠券

需要迁移的关键服务：
- `strategy_service.py` - 策略 CRUD、Excel 导入/导出、智能短信策略
- `audience_service.py` - 动态分群、SQL 标签、第三方同步
- `schedule_service.py` - 时区感知调度、单次/重复执行
- 多通道服务：`sms_service`、`wecom_service`、`wx_service`、`email_service`、`coupon_service`

## 重要约束

### 前端
- **禁止使用 Tailwind CSS 或原子类 CSS 库** - 仅使用 Element Plus + 纯 SCSS
- **禁止使用 TypeScript** - 使用纯 JavaScript + Vue 3 Composition API
- 必须遵循 `AGENTS.md` 中定义的现有代码风格和模式

### 后端
- **禁止类型抑制** - 永远不要使用 `as any`、`@ts-ignore` 或类似的 Python 等价物
- 必须使用 Ruff 进行 linting，提交前修复问题
- 必须遵循 `AGENTS.md` 中定义的现有代码风格和模式
- **Async/Await**：所有数据库操作必须使用 async/await 模式
- **响应格式**：必须使用 `ResponseUtil.success()` 和 `ResponseUtil.failure()` 以保持响应一致
- **数据库选择**：
  - **PostgreSQL**：业务数据存储，使用 asyncpg 驱动
  - **ClickHouse**：分析数据存储，使用 clickhouse-connect 库

### 两者通用
- 遵循现有模式 - 不要在讨论之前引入新框架
- 迁移期间保持与旧系统的一致性（相同的数据模型、相同的业务逻辑）
- 工作流画布数据必须遵循 Tracardi/MA 工业标准格式
- **必须**在迁移期间尽可能保持向后兼容

### 架构约束
- 旧版 Dynames.Enterprise.Api 是 C#/.NET Core - Bastion 是 Python/FastAPI
- 迁移必须保留业务逻辑和数据模型
- 旧系统使用 PostgreSQL + ClickHouse - Bastion 将重构为相同架构
- 新工作流执行引擎将从零构建（受 Tracardi 启发但不是直接复制）

## 外部依赖

### 当前
- **PostgreSQL**：主数据库，用于工作流定义和业务数据存储
- **ClickHouse**：分析数据库，用于用户标签、分群、转化效果等（与旧系统一致）
- **LogicFlow**：开源工作流画布框架（MIT 许可）
- **Element Plus**：UI 组件库（MIT 许可）

### 计划
- **APScheduler**：Python 任务调度库（MIT 许可）
- **Redis Pub/Sub**：事件驱动架构（事件匹配和触发）
- **Celery + Redis**：分布式任务队列，用于异步执行和重试（BSD 许可）
- **Tracardi**：仅作架构参考（Apache 2.0 许可）- 不直接集成

### 第三方服务（来自旧系统）
- 短信提供商：阿里云、腾讯云等
- 微信服务：公众号 API、企业微信 API
- 邮件提供商：SMTP、第三方邮件服务
- 优惠券管理：平台特定优惠券分发

## 迁移参考

详细的迁移技术规范，请参阅：
- `.sisyphus/plans/dynames-workflow-integration-solution.md` - 综合技术集成方案
- `docs/ma-workflow-engine-technical-design.md` - 工作流引擎技术设计
- `AGENTS.md` - 代码风格和开发指南

## 数据库迁移计划

### 当前状态
- Backend 当前使用 MySQL 作为主数据库
- 旧系统（Dynames.Enterprise.Api）使用 PostgreSQL + ClickHouse

### 迁移目标
将 Backend 数据库架构重构为：
1. **PostgreSQL（主数据库）**
   - 替代当前 MySQL
   - 用于业务数据存储（策略、人群、内容、工作流定义等）
   - 使用 asyncpg 驱动（异步 PostgreSQL 驱动）

2. **ClickHouse（分析数据库）**
   - 保持与旧系统一致
   - 用于高性能分析查询
   - 用于用户标签、分群、转化效果等数据

3. **ORM 调整**
   - SQLAlchemy 配置支持双数据库连接
   - PGSQL 存储层：使用 asyncpg
   - ClickHouse 存储层：使用 clickhouse-connect

### 迁移步骤（参考）
1. 修改 `backend/app/config/env.py` 添加 PostgreSQL 配置
2. 创建 `backend/app/service/storage/pgsql/` 存储层（替代 MySQL）
3. 保留 `backend/app/service/storage/clickhouse/` 存储层（参考旧系统集成）
4. 数据库连接池配置：
   - PostgreSQL 连接池：SQLAlchemy asyncpg
   - ClickHouse 连接池：clickhouse-connect
