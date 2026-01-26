# Change: 添加 PostgreSQL 存储层

## Why

根据 `project.md` 中的数据库迁移计划，Bastion 需要将当前使用 MySQL 的存储层重构为 PostgreSQL，以便与旧系统（Dynames.Enterprise.Api）保持一致的数据库架构。这是迈向生产级营销自动化平台的第一步。

## What Changes

### 新增功能
- **新增 PostgreSQL 存储层**：在 `backend/app/service/storage/pgsql/` 下创建完整的存储层实现，与现有 MySQL 存储层保持相同的代码风格和架构
- **提供 PostgreSQL 建表脚本**：生成对应的 `workflow.sql` 文件，用于 PostgreSQL 数据库初始化
- **保持 MySQL 存储层不变**：不删除或修改现有的 `mysql/` 目录，实现并行支持

### 技术要点
- 使用 `asyncpg` 替代 `asyncmy` 作为 PostgreSQL 驱动
- 使用 PostgreSQL 的 `INSERT ... ON CONFLICT DO UPDATE` 替代 MySQL 的 `INSERT ... ON DUPLICATE KEY UPDATE`
- 数据类型适配：`tinyint(1)` → `BOOLEAN`，`json` → `JSONB`
- 数据库连接 URL 格式适配：`postgresql+asyncpg://...`

### 数据库表结构
- `workflow` 表：营销流程定义表，包含画布数据（JSONB）、状态管理、审计字段

## Impact

### 影响的规范
- 当前没有活跃的规范，这是一个新增能力

### 影响的代码
- **新增目录**：`backend/app/service/storage/pgsql/`
  - `engine.py` - PostgreSQL 数据库引擎
  - `query_service.py` - PostgreSQL 查询服务
  - `schema/table.py` - SQLAlchemy 表定义（使用 PostgreSQL 数据类型）
  - `service/table_service.py` - 表服务基类
  - `service/workflow_service.py` - 工作流服务
  - `service/table_filter.py` - 查询过滤条件
  - `mapping/workflow_mapping.py` - 数据映射
  - `mapping/response_mapping.py` - 响应映射
  - `mapping/utils.py` - 映射工具函数
  - `utils/select_result.py` - 查询结果封装

- **新增文件**：`backend/sql/workflow_pg.sql` - PostgreSQL 建表脚本

- **不受影响**：
  - 现有的 `backend/app/service/storage/mysql/` 目录保持不变
  - 控制器层、服务层、领域模型层无需修改（目前使用 MySQL，后续逐步迁移）

### 破坏性变更
- **无**：这是一个纯新增功能，不影响现有代码

### 后续依赖
- 此变更为后续的数据库迁移和工作流引擎实现提供基础
- 未来需要添加 PostgreSQL 配置到 `backend/app/config/env.py`
- 未来需要考虑如何逐步迁移现有 MySQL 数据到 PostgreSQL
