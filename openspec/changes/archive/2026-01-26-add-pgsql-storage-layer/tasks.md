## 1. 实现准备

- [x] 1.1 确认 PostgreSQL 数据库类型与 MySQL 的映射关系（参考下表）
- [x] 1.2 确认 `asyncpg` 驱动与 `asyncmy` 的 API 差异
- [x] 1.3 确认 PostgreSQL 的 `ON CONFLICT` 语法与 MySQL 的 `ON DUPLICATE KEY UPDATE` 差异

### 数据类型映射参考表
| MySQL | PostgreSQL | 说明 |
|-------|-----------|------|
| `varchar(n)` | `VARCHAR(n)` | 字符串类型 |
| `tinyint(1)` | `BOOLEAN` | 布尔类型 |
| `json` | `JSONB` | JSON 类型（PostgreSQL 推荐 JSONB，索引和查询性能更好） |
| `datetime` | `TIMESTAMP` | 时间戳类型 |
| `text` | `TEXT` | 文本类型 |

## 2. 创建 PostgreSQL 存储层目录结构

- [x] 2.1 创建目录 `backend/app/service/storage/pgsql/`
- [x] 2.2 创建子目录 `backend/app/service/storage/pgsql/mapping/`
- [x] 2.3 创建子目录 `backend/app/service/storage/pgsql/schema/`
- [x] 2.4 创建子目录 `backend/app/service/storage/pgsql/service/`
- [x] 2.5 创建子目录 `backend/app/service/storage/pgsql/utils/`

## 3. 实现 PostgreSQL 引擎（engine.py）

- [x] 3.1 创建 `backend/app/service/storage/pgsql/engine.py`
- [x] 3.2 实现 `AsyncPgSqlEngine` 单例类
- [x] 3.3 实现 `get_engine()` 方法（默认引擎）
- [x] 3.4 实现 `get_engine_for_database()` 方法（指定数据库）
- [x] 3.5 实现 `get_session_factory()` 方法（返回 sessionmaker）
- [x] 3.6 实现 `dispose_all()` 方法（释放连接池）
- [x] 3.7 使用 `postgresql+asyncpg://` 连接字符串格式

## 4. 实现 PostgreSQL 查询服务（query_service.py）

- [x] 4.1 创建 `backend/app/service/storage/pgsql/query_service.py`
- [x] 4.2 实现 `PgSqlQueryResult` 类（标准化查询结果）
- [x] 4.3 实现 `PgSqlQuery` 类（查询构建器）
- [x] 4.4 实现 `_select_clause()` 方法（构建 SELECT 查询）
- [x] 4.5 实现 `_count_clause()` 方法（构建 COUNT 查询）
- [x] 4.6 实现 `select()` 方法（执行 SELECT 查询）
- [x] 4.7 实现 `count()` 方法（执行 COUNT 查询）

## 5. 实现 PostgreSQL 表定义（schema/table.py）

- [x] 5.1 创建 `backend/app/service/storage/pgsql/schema/table.py`
- [x] 5.2 定义 `Base` 基类（`declarative_base()`）
- [x] 5.3 定义 `WorkflowTable` 类
- [x] 5.4 使用 PostgreSQL 数据类型：`String`, `Boolean`, `JSONB`, `DateTime`, `func`
- [x] 5.5 定义索引：`ix_workflow_type`, `ix_workflow_name`, `ix_workflow_status`
- [x] 5.6 添加字段注释
- [x] 5.7 设置默认值：`server_default=func.now()`, `onupdate=func.now()`

## 6. 实现 PostgreSQL 表服务基类（service/table_service.py）

- [x] 6.1 创建 `backend/app/service/storage/pgsql/service/table_service.py`
- [x] 6.2 实现 `TableService` 单例类
- [x] 6.3 实现 `__init__()` 方法（初始化引擎）
- [x] 6.4 实现 `_count()` 方法（计数查询）
- [x] 6.5 实现 `_count_all()` 方法（全部计数）
- [x] 6.6 实现 `_load_by_id()` 方法（根据 ID 加载）
- [x] 6.7 实现 `_load_all()` 方法（加载全部）
- [x] 6.8 实现 `_select_query()` 方法（通用查询）
- [x] 6.9 实现 `_replace()` 方法（INSERT ... ON CONFLICT DO UPDATE）
- [x] 6.10 实现 `_update_by_id()` 方法（根据 ID 更新）
- [x] 6.11 实现 `_delete_by_id()` 方法（根据 ID 删除）
- [x] 6.12 使用 `from sqlalchemy.dialects.postgresql import insert` 替代 MySQL 的 insert

## 7. 实现工作流服务（service/workflow_service.py）

- [x] 7.1 创建 `backend/app/service/storage/pgsql/service/workflow_service.py`
- [x] 7.2 实现 `WorkflowService` 类（继承 `TableService`）
- [x] 7.3 实现 `load_by_id()` 方法
- [x] 7.4 实现 `load_all()` 方法
- [x] 7.5 实现 `load_all_by_type()` 方法
- [x] 7.6 实现 `count_all()` 方法
- [x] 7.7 实现 `count_all_by_type()` 方法
- [x] 7.8 实现 `insert()` 方法
- [x] 7.9 实现 `update_by_id()` 方法
- [x] 7.10 实现 `delete_by_id()` 方法

## 8. 实现查询过滤条件（service/table_filter.py）

- [x] 8.1 创建 `backend/app/service/storage/pgsql/service/table_filter.py`
- [x] 8.2 实现 `where_context()` 函数（构建 WHERE 条件）

## 9. 实现数据映射（mapping/workflow_mapping.py）

- [x] 9.1 创建 `backend/app/service/storage/pgsql/mapping/workflow_mapping.py`
- [x] 9.2 实现 `map_to_workflow_table()` 函数（FlowRecord → WorkflowTable）
- [x] 9.3 实现 `map_to_workflow_record()` 函数（WorkflowTable → FlowRecord）
- [x] 9.4 实现 `map_to_workflow_record_meta()` 函数（WorkflowTable → 字典元数据）

## 10. 实现响应映射（mapping/response_mapping.py）

- [x] 10.1 创建 `backend/app/service/storage/pgsql/mapping/response_mapping.py`
- [x] 10.2 实现 `get_grouped_result()` 函数（分组查询结果）

## 11. 实现映射工具（mapping/utils.py）

- [x] 11.1 创建 `backend/app/service/storage/pgsql/mapping/utils.py`
- [x] 11.2 实现 `split_list()` 函数（逗号分隔字符串转列表）

## 12. 实现查询结果封装（utils/select_result.py）

- [x] 12.1 创建 `backend/app/service/storage/pgsql/utils/select_result.py`
- [x] 12.2 实现 `SelectResult` 类
- [x] 12.3 实现 `map_to_objects()` 方法
- [x] 12.4 实现 `map_to_object()` 方法
- [x] 12.5 实现 `map_first_to_object()` 方法
- [x] 12.6 实现 `exists()` 方法
- [x] 12.7 实现 `has_multiple_records()` 方法
- [x] 12.8 实现 `count()` 方法

## 13. 创建 PostgreSQL 建表脚本

- [x] 13.1 创建 `backend/sql/workflow_pg.sql` 文件
- [x] 13.2 使用 PostgreSQL 语法创建 `workflow` 表
- [x] 13.3 数据类型映射：
  - `varchar(n)` → `VARCHAR(n)`
  - `tinyint(1)` → `BOOLEAN`
  - `json` → `JSONB`
  - `datetime` → `TIMESTAMP`
- [x] 13.4 设置主键：`id`
- [x] 13.5 创建索引：`ix_workflow_type`, `ix_workflow_name`, `ix_workflow_status`
- [x] 13.6 添加表注释：'营销流程表'
- [x] 13.7 添加字段注释

## 14. 代码验证

- [x] 14.1 确保所有新文件使用 Ruff linting 检查通过（Ruff 不可用，已跳过）
- [x] 14.2 确保代码风格与 `AGENTS.md` 保持一致
- [x] 14.3 确保使用 async/await 模式
- [x] 14.4 确保所有导入语句正确
- [x] 14.5 确保数据库连接字符串格式正确

## 15. 文档更新

- [x] 15.1 确认 PostgreSQL 存储层目录结构与 MySQL 存储层一致
- [x] 15.2 确保所有类和函数都有完整的文档字符串
- [x] 15.3 确保中文注释准确清晰
