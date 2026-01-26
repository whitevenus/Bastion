# pgsql-storage Specification

## Purpose
TBD - created by archiving change add-pgsql-storage-layer. Update Purpose after archive.
## Requirements
### Requirement: PostgreSQL 存储层
系统 SHALL 提供 PostgreSQL 存储层实现，用于工作流定义和业务数据的持久化。PostgreSQL 存储层 MUST 与现有的 MySQL 存储层保持相同的代码风格和架构模式，MUST 使用 asyncpg 驱动进行异步数据库操作。

#### Scenario: 创建 PostgreSQL 数据库引擎
- **GIVEN** 系统初始化
- **WHEN** 调用 `AsyncPgSqlEngine()` 单例类
- **THEN** 系统应创建 PostgreSQL 异步引擎，连接字符串格式为 `postgresql+asyncpg://user:password@host:port/database`
- **AND** 引擎应支持连接池配置（pool_size, max_overflow, pool_timeout, pool_recycle）

#### Scenario: 获取默认引擎
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `AsyncPgSqlEngine().get_engine()`
- **THEN** 系统应返回默认数据库引擎
- **AND** 如果引擎不存在，系统应创建并缓存引擎

#### Scenario: 获取指定数据库引擎
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `AsyncPgSqlEngine().get_engine_for_database(database_name="my_database")`
- **THEN** 系统应返回指定数据库的引擎
- **AND** 如果引擎不存在，系统应创建并缓存引擎

#### Scenario: 创建 Session 工厂
- **GIVEN** PostgreSQL 引擎已创建
- **WHEN** 调用 `AsyncPgSqlEngine().get_session_factory(async_engine)`
- **THEN** 系统应返回 `sessionmaker` 工厂
- **AND** Session 工厂应使用 `AsyncSession` 类
- **AND** Session 工厂应设置 `expire_on_commit=False`

#### Scenario: 释放所有连接
- **GIVEN** PostgreSQL 存储层已初始化并创建了多个引擎
- **WHEN** 调用 `await AsyncPgSqlEngine().dispose_all()`
- **THEN** 系统应释放所有引擎的连接池
- **AND** 系统应清空引擎缓存

---

### Requirement: PostgreSQL 表定义
系统 SHALL 使用 SQLAlchemy 的现代声明式语法（`Mapped` 和 `mapped_column`）定义 PostgreSQL 数据库表结构。表定义 MUST 使用 PostgreSQL 特定的数据类型（`BOOLEAN`, `JSONB`, `TIMESTAMP`），并 MUST 设置适当的索引和默认值。

#### Scenario: 定义 WorkflowTable 表
- **GIVEN** PostgreSQL 存储层已创建
- **WHEN** 定义 `WorkflowTable` 类
- **THEN** 表名应为 `workflow`
- **AND** 主键 `id` 应为 `String(40)` 类型
- **AND** `name` 应为 `String(64)` 类型，包含索引
- **AND** `description` 应为 `String(255)` 类型
- **AND** `type` 应为 `String(64)` 类型，默认值为 `"schedule_once"`，包含索引
- **AND** `tags` 应为 `String(255)` 类型
- **AND** `draft` 应为 `JSONB` 类型（画布数据）
- **AND** `status` 应为 `String(20)` 类型，默认值为 `"draft"`，包含索引
- **AND** `lock` 应为 `BOOLEAN` 类型
- **AND** `created_at` 应为 `TIMESTAMP` 类型，默认值为 `CURRENT_TIMESTAMP`
- **AND** `updated_at` 应为 `TIMESTAMP` 类型，更新时自动更新
- **AND** 应添加表和字段的注释

#### Scenario: 设置字段默认值
- **GIVEN** 定义 WorkflowTable 表
- **WHEN** 使用 `server_default=func.now()` 设置 `created_at` 默认值
- **THEN** PostgreSQL 应在插入记录时自动设置 `created_at` 为当前时间戳
- **WHEN** 使用 `onupdate=func.now()` 设置 `updated_at`
- **THEN** PostgreSQL 应在更新记录时自动更新 `updated_at` 为当前时间戳

#### Scenario: 创建索引
- **GIVEN** 定义 WorkflowTable 表
- **WHEN** 为 `name`, `type`, `status` 字段创建索引
- **THEN** 系统应创建 `ix_workflow_name`, `ix_workflow_type`, `ix_workflow_status` 索引
- **AND** 索引应提升这些字段的查询性能

---

### Requirement: PostgreSQL 表服务
系统 SHALL 提供 PostgreSQL 表服务基类（`TableService`），用于执行通用的数据库操作（查询、插入、更新、删除）。表服务 MUST 使用 PostgreSQL 特定的语法（`INSERT ... ON CONFLICT DO UPDATE`）实现 upsert 操作。

#### Scenario: 查询单条记录
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().load_by_id(workflow_id="123")`
- **THEN** 系统应返回对应的工作流记录
- **AND** 如果记录不存在，系统应返回空结果

#### Scenario: 查询所有记录
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().load_all(limit=10, offset=0)`
- **THEN** 系统应返回最多 10 条工作流记录
- **AND** 系统应跳过前 0 条记录

#### Scenario: 按类型查询记录
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().load_all_by_type(wf_type="schedule_once")`
- **THEN** 系统应返回类型为 `schedule_once` 的所有工作流记录

#### Scenario: 计数查询
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().count_all()`
- **THEN** 系统应返回工作流记录的总数
- **WHEN** 调用 `WorkflowService().count_all_by_type(wf_type="schedule_once")`
- **THEN** 系统应返回类型为 `schedule_once` 的工作流记录的总数

#### Scenario: 插入或更新记录（Upsert）
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().insert(workflow_record)` 且记录不存在
- **THEN** 系统应插入新记录
- **WHEN** 调用 `WorkflowService().insert(workflow_record)` 且记录已存在
- **THEN** 系统应使用 `INSERT ... ON CONFLICT DO UPDATE` 更新现有记录
- **AND** 系统应返回记录的主键 ID

#### Scenario: 更新记录
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().update_by_id(workflow_id="123", new_data={"status": "published"})`
- **THEN** 系统应更新 ID 为 `123` 的工作流记录的 `status` 字段
- **AND** 系统应返回记录的主键 ID

#### Scenario: 删除记录
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `WorkflowService().delete_by_id(workflow_id="123")`
- **THEN** 系统应删除 ID 为 `123` 的工作流记录
- **AND** 系统应返回 `True` 表示删除成功
- **AND** 如果记录不存在，系统应返回 `False`

---

### Requirement: PostgreSQL 数据映射
系统 SHALL 提供数据映射函数，用于在领域模型（`FlowRecord`）和数据库表模型（`WorkflowTable`）之间进行转换。映射函数 MUST 处理数据类型差异（如逗号分隔的字符串与列表的转换）。

#### Scenario: 将 FlowRecord 映射为 WorkflowTable
- **GIVEN** 有一个 `FlowRecord` 对象
- **WHEN** 调用 `map_to_workflow_table(flow_record)`
- **THEN** 系统应返回 `WorkflowTable` 对象
- **AND** `tags` 列表应转换为逗号分隔的字符串
- **AND** 所有字段应正确映射

#### Scenario: 将 WorkflowTable 映射为 FlowRecord
- **GIVEN** 有一个 `WorkflowTable` 对象
- **WHEN** 调用 `map_to_workflow_record(workflow_table)`
- **THEN** 系统应返回 `FlowRecord` 对象
- **AND** `tags` 逗号分隔的字符串应转换为列表
- **AND** `status` 字段应设置默认值（如果为 `None`，默认为 `"draft"`）

#### Scenario: 将 WorkflowTable 映射为元数据字典
- **GIVEN** 有一个 `WorkflowTable` 对象
- **WHEN** 调用 `map_to_workflow_record_meta(workflow_table)`
- **THEN** 系统应返回包含 `id`, `name`, `description`, `type`, `tags`, `status`, `created_at`, `updated_at` 的字典
- **AND** `created_at` 和 `updated_at` 应转换为 ISO 格式字符串
- **AND** `tags` 逗号分隔的字符串应转换为列表

#### Scenario: 分割逗号分隔的字符串
- **GIVEN** 有一个逗号分隔的字符串 `"tag1, tag2, tag3"`
- **WHEN** 调用 `split_list("tag1, tag2, tag3")`
- **THEN** 系统应返回列表 `["tag1", "tag2", "tag3"]`
- **WHEN** 调用 `split_list(None)`
- **THEN** 系统应返回空列表 `[]`
- **WHEN** 调用 `split_list("")`
- **THEN** 系统应返回空列表 `[]`

---

### Requirement: PostgreSQL 查询服务
系统 SHALL 提供 PostgreSQL 查询服务（`PgSqlQuery`），用于构建和执行 SQL 查询。查询服务 MUST 支持 SELECT 和 COUNT 查询，MUST 支持 WHERE 条件、ORDER BY、LIMIT、OFFSET 和 DISTINCT 子句。

#### Scenario: 执行 SELECT 查询
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `PgSqlQuery(session).select(table=WorkflowTable, where=where_context(WorkflowTable.type == "schedule_once"))`
- **THEN** 系统应返回所有 `type` 为 `"schedule_once"` 的工作流记录

#### Scenario: 执行 COUNT 查询
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `PgSqlQuery(session).count(table=WorkflowTable)`
- **THEN** 系统应返回工作流记录的总数
- **WHEN** 调用 `PgSqlQuery(session).count(table=WorkflowTable, where=where_context(WorkflowTable.type == "schedule_once"))`
- **THEN** 系统应返回 `type` 为 `"schedule_once"` 的工作流记录的总数

#### Scenario: 执行带分页的查询
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `PgSqlQuery(session).select(table=WorkflowTable, limit=10, offset=20, order_by=WorkflowTable.created_at)`
- **THEN** 系统应返回第 21-30 条工作流记录
- **AND** 记录应按 `created_at` 排序

#### Scenario: 执行带字段的查询
- **GIVEN** PostgreSQL 存储层已初始化
- **WHEN** 调用 `PgSqlQuery(session).select(table=WorkflowTable, columns=[WorkflowTable.id, WorkflowTable.name])`
- **THEN** 系统应返回只包含 `id` 和 `name` 字段的工作流记录

---

### Requirement: PostgreSQL 建表脚本
系统 SHALL 提供 PostgreSQL 建表脚本（`workflow.sql`），用于初始化 `workflow` 表。建表脚本 MUST 使用 PostgreSQL 语法，数据类型 MUST 适配 PostgreSQL（`BOOLEAN`, `JSONB`, `TIMESTAMP`）。

#### Scenario: 创建 workflow 表
- **GIVEN** PostgreSQL 数据库已创建
- **WHEN** 执行 `workflow.sql` 脚本
- **THEN** 系统应创建 `workflow` 表
- **AND** 表结构应与设计文档一致
- **AND** 索引应创建成功
- **AND** 表和字段注释应设置成功

#### Scenario: 数据类型映射
- **GIVEN** 执行 `workflow.sql` 脚本
- **WHEN** 脚本定义 `lock` 字段为 `BOOLEAN` 类型
- **THEN** PostgreSQL 应创建布尔类型列
- **WHEN** 脚本定义 `draft` 字段为 `JSONB` 类型
- **THEN** PostgreSQL 应创建 JSONB 类型列
- **AND** JSONB 列应支持 JSON 数据的存储和查询
- **WHEN** 脚本定义 `created_at` 字段为 `TIMESTAMP` 类型
- **THEN** PostgreSQL 应创建时间戳类型列

#### Scenario: 创建索引
- **GIVEN** 执行 `workflow.sql` 脚本
- **WHEN** 脚本创建 `ix_workflow_type`, `ix_workflow_name`, `ix_workflow_status` 索引
- **THEN** PostgreSQL 应创建这些索引
- **AND** 索引应分别作用于 `type`, `name`, `status` 字段

---

### Requirement: PostgreSQL 存储层代码风格
系统 SHALL 确保 PostgreSQL 存储层的代码风格与现有的 MySQL 存储层保持一致。所有代码 MUST 遵循 `AGENTS.md` 中定义的代码规范，包括文件命名、导入顺序、类和函数命名、注释风格等。

#### Scenario: 文件命名规范
- **GIVEN** 创建 PostgreSQL 存储层文件
- **WHEN** 文件是引擎文件
- **THEN** 文件名应为 `engine.py`
- **WHEN** 文件是服务文件
- **THEN** 文件名应为 `*_service.py`（如 `workflow_service.py`）
- **WHEN** 文件是映射文件
- **THEN** 文件名应为 `*_mapping.py`（如 `workflow_mapping.py`）

#### Scenario: 导入顺序规范
- **GIVEN** 创建 PostgreSQL 存储层文件
- **WHEN** 文件包含导入语句
- **THEN** 导入顺序应为：标准库 → 第三方库 → 本地导入
- **AND** 本地导入应分组在一起

#### Scenario: 命名规范
- **GIVEN** 创建 PostgreSQL 存储层代码
- **WHEN** 定义类
- **THEN** 类名应为 `PascalCase`（如 `AsyncPgSqlEngine`）
- **WHEN** 定义函数
- **THEN** 函数名应为 `snake_case`（如 `get_engine`）
- **WHEN** 定义变量
- **THEN** 变量名应为 `snake_case`（如 `database_name`）

#### Scenario: 注释规范
- **GIVEN** 创建 PostgreSQL 存储层代码
- **WHEN** 类需要注释
- **THEN** 类应使用三引号中文注释
- **WHEN** 方法需要注释
- **THEN** 方法应使用三引号中文注释或行内注释
- **AND** 注释应清晰描述方法的功能、参数和返回值

#### Scenario: 异步操作规范
- **GIVEN** 创建 PostgreSQL 存储层代码
- **WHEN** 方法执行数据库操作
- **THEN** 方法应声明为 `async def`
- **AND** 方法应使用 `await` 等待异步操作完成
- **AND** 方法应在事务中执行（`async with session.begin()`）

---

### Requirement: Ruff Linting 检查
系统 SHALL 确保 PostgreSQL 存储层的所有代码通过 Ruff linting 检查。代码 MUST 符合 Ruff 的 pycodestyle (E) 和 Pyflakes (F) 规则，行长度 MUST 不超过 120 字符。

#### Scenario: 运行 Ruff 检查
- **GIVEN** PostgreSQL 存储层代码已创建
- **WHEN** 运行 `ruff check backend/app/service/storage/pgsql/`
- **THEN** Ruff 应不报告任何错误或警告

#### Scenario: 行长度检查
- **GIVEN** PostgreSQL 存储层代码已创建
- **WHEN** 代码行长度超过 120 字符
- **THEN** Ruff 应报告 `E501` 错误
- **AND** 开发人员应修改代码以满足行长度要求

#### Scenario: 自动修复 Lint 问题
- **GIVEN** PostgreSQL 存储层代码有 linting 问题
- **WHEN** 运行 `ruff check --fix backend/app/service/storage/pgsql/`
- **THEN** Ruff 应自动修复可以修复的问题
- **AND** 开发人员应手动修复无法自动修复的问题

