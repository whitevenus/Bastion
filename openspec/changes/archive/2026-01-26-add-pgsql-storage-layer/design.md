## Context

Bastion 项目当前使用 MySQL 作为主数据库，存储工作流定义和业务数据。根据 `project.md` 中的数据库迁移计划，需要将存储层重构为 PostgreSQL，以便与旧系统（Dynames.Enterprise.Api）保持一致的数据库架构。

### 约束条件
- 必须保持现有的 MySQL 存储层不变（不删除或修改 `backend/app/service/storage/mysql/` 目录）
- 必须保持与 MySQL 存储层相同的代码风格和架构模式
- 必须使用 asyncpg 驱动（异步 PostgreSQL 驱动）
- 必须使用 async/await 模式进行所有数据库操作
- 必须遵循 `AGENTS.md` 中定义的代码风格

## Goals / Non-Goals

### Goals
- 创建完整的 PostgreSQL 存储层实现，与现有 MySQL 存储层保持相同的目录结构和代码风格
- 生成对应的 PostgreSQL 建表脚本（`workflow.sql`）
- 支持工作流定义的增删改查操作
- 确保代码通过 Ruff linting 检查

### Non-Goals
- 不修改现有的 MySQL 存储层（实现并行支持）
- 不迁移现有数据（数据迁移将在后续步骤完成）
- 不修改控制器层、服务层、领域模型层（这些层目前使用 MySQL，后续逐步迁移）
- 不添加 PostgreSQL 配置到 `env.py`（配置添加将在后续步骤完成）

## Decisions

### Decision 1: 保持相同的目录结构和代码风格
**理由**：
- 降低开发人员的学习成本
- 便于后续代码审查和维护
- 保持架构一致性

**实现**：
- `backend/app/service/storage/pgsql/` 目录结构与 `backend/app/service/storage/mysql/` 完全相同
- 所有类和函数命名保持一致
- 代码注释和文档字符串保持一致

### Decision 2: 使用 asyncpg 驱动
**理由**：
- asyncpg 是最快的 PostgreSQL 异步驱动
- 符合项目的技术栈要求（`project.md` 中明确要求使用 asyncpg）
- 与 SQLAlchemy 的异步模式完美集成

**实现**：
- 使用 `create_async_engine()` 创建引擎
- 连接字符串格式：`postgresql+asyncpg://user:password@host:port/database`
- 使用 `AsyncSession` 和 `sessionmaker()`

### Decision 3: 使用 PostgreSQL 的 INSERT ... ON CONFLICT DO UPDATE
**理由**：
- PostgreSQL 使用 `ON CONFLICT` 语法实现 upsert
- MySQL 使用 `ON DUPLICATE KEY UPDATE` 语法
- 需要适配 PostgreSQL 的方言特性

**实现**：
```python
from sqlalchemy.dialects.postgresql import insert

stmt = insert(table).values(**data)
upsert_stmt = stmt.on_conflict_do_update(
    index_elements=[table.id],
    set_=update_dict
)
```

### Decision 4: 数据类型映射
**理由**：
- PostgreSQL 的数据类型与 MySQL 有差异
- 需要确保数据类型兼容和性能优化

**实现**：
- `tinyint(1)` → `BOOLEAN`：PostgreSQL 的原生布尔类型
- `json` → `JSONB`：JSONB 提供更好的索引和查询性能
- `datetime` → `TIMESTAMP`：PostgreSQL 的时间戳类型
- `varchar(n)` → `VARCHAR(n)`：字符串类型保持不变

### Decision 5: 使用 SQLAlchemy 的 `Mapped` 和 `mapped_column`
**理由**：
- 这是 SQLAlchemy 2.0+ 的现代声明方式
- 与现有 MySQL 存储层的代码风格保持一致
- 提供更好的类型提示

**实现**：
```python
from sqlalchemy.orm import Mapped, mapped_column

id: Mapped[str] = mapped_column(String(40), primary_key=True)
```

## Risks / Trade-offs

### Risk 1: 数据库方言差异导致的兼容性问题
**描述**：PostgreSQL 和 MySQL 在某些语法和函数上有差异，可能导致代码不兼容。

**缓解措施**：
- 仔细测试每个数据库操作
- 参考 SQLAlchemy 的 PostgreSQL 方言文档
- 在查询服务中使用 SQLAlchemy 的高层 API（而非原生 SQL）

### Risk 2: JSONB 类型的使用差异
**描述**：PostgreSQL 的 JSONB 类型与 MySQL 的 JSON 类型在查询语法上有差异。

**缓解措施**：
- 目前只存储和读取 JSON 数据，不进行复杂的 JSON 查询
- 如果后续需要 JSON 查询，再使用 PostgreSQL 的 JSONB 操作符

### Risk 3: 连接池配置差异
**描述**：asyncpg 和 asyncmy 的连接池配置参数可能有差异。

**缓解措施**：
- 保持现有的连接池配置参数不变
- 测试连接池的性能和稳定性

## Migration Plan

### 阶段 1：创建 PostgreSQL 存储层（本提案）
1. 创建 `backend/app/service/storage/pgsql/` 目录结构
2. 实现 PostgreSQL 引擎、查询服务、表定义、服务层、映射层
3. 生成 PostgreSQL 建表脚本（`workflow.sql`）
4. 验证代码通过 linting 检查

### 阶段 2：添加 PostgreSQL 配置（后续提案）
1. 在 `backend/app/config/env.py` 中添加 PostgreSQL 配置
2. 测试 PostgreSQL 连接

### 阶段 3：数据迁移（后续提案）
1. 编写数据迁移脚本（MySQL → PostgreSQL）
2. 测试数据迁移的完整性和一致性

### 阶段 4：逐步迁移业务层（后续提案）
1. 修改控制器层使用 PostgreSQL 存储
2. 修改服务层使用 PostgreSQL 存储
3. 保留 MySQL 存储层作为备份，直到完全迁移完成

### 阶段 5：清理（后续提案）
1. 删除 MySQL 存储层
2. 清理 MySQL 相关依赖

## Open Questions

1. **Q**: 是否需要在 PostgreSQL 建表脚本中包含初始化数据？
   - **A**: 不需要，当前 `workflow` 表没有初始化数据。

2. **Q**: 是否需要在 PostgreSQL 建表脚本中添加触发器或存储过程？
   - **A**: 不需要，当前表结构使用 `server_default=func.now()` 和 `onupdate=func.now()` 实现自动时间戳，无需触发器。

3. **Q**: 是否需要在 PostgreSQL 建表脚本中添加外键约束？
   - **A**: 不需要，当前 `workflow` 表没有外键关系。

4. **Q**: PostgreSQL 的 JSONB 类型是否会影响现有代码？
   - **A**: 不会，SQLAlchemy 会自动处理 JSON/JSONB 的序列化和反序列化，业务层代码无需修改。

5. **Q**: 如何确保 PostgreSQL 存储层的性能与 MySQL 存储层一致？
   - **A**: 通过创建相同的索引（`ix_workflow_type`, `ix_workflow_name`, `ix_workflow_status`），并测试查询性能。
