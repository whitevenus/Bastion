# Design: atom 命令行工具架构设计

## 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    atom CLI 工具                           │
├─────────────────────────────────────────────────────────────┤
│  入口: backend/cli.py                                     │
│  框架: cappa (声明式 CLI 解析)                            │
│  输出: rich (美观的控制台输出)                             │
├─────────────────────────────────────────────────────────────┤
│  命令结构:                                                │
│  ├── init       - 项目初始化                               │
│  ├── run        - 启动开发服务器                           │
│  ├── db         - 数据库管理                               │
│  │   ├── create  - 创建数据库                              │
│  │   ├── drop    - 删除数据库                              │
│  │   ├── reset   - 重置数据库                              │
│  │   ├── migrate - 执行迁移                                │
│  │   └── seed    - 插入种子数据                           │
│  ├── sql <file> - 执行 SQL 脚本                            │
│  └── version    - 显示版本信息                             │
└─────────────────────────────────────────────────────────────┘
```

## 模块设计

### 文件结构

```
backend/
├── cli.py                    # CLI 工具主入口
└── cli/                     # CLI 模块（可选，用于组织大型 CLI）
    ├── __init__.py
    ├── commands/            # 命令实现
    │   ├── __init__.py
    │   ├── init.py         # init 命令
    │   ├── run.py          # run 命令
    │   ├── db.py           # db 命令组
    │   └── sql.py         # sql 命令
    └── utils/              # CLI 工具函数
        ├── __init__.py
        ├── config.py       # CLI 配置工具
        ├── database.py     # 数据库操作工具
        └── output.py      # 输出格式化工具
```

### 核心模块说明

#### 1. CLI 入口 (`cli.py`)

**职责**：
- 定义顶层命令结构
- 解析命令行参数
- 路由到对应的命令处理器

**技术要点**：
```python
import asyncio
import cappa
from rich.console import Console

console = Console()

@cappa.command(help="Bastion 开发命令行工具")
@dataclass
class AtomCLI:
    subcmd: cappa.Subcommands[Init | Run | Db | Sql | Version] = None

    async def __call__(self) -> None:
        if self.subcmd is None:
            self.show_help()
        else:
            await self.subcmd()

def main() -> None:
    asyncio.run(cappa.invoke_async(AtomCLI))
```

#### 2. Init 命令 (`cli/commands/init.py`)

**职责**：
- 交互式创建 `.env` 文件
- 配置数据库连接信息
- 可选：自动初始化数据库

**执行流程**：
```
1. 检查 .env.example 是否存在
2. 读取 .env.example 内容
3. 交互式询问用户配置：
   - 数据库类型（MySQL/PostgreSQL）
   - 数据库连接信息（host, port, user, password, database）
   - 应用配置（port, debug, reload）
4. 生成安全的密钥（如需要）
5. 写入 .env 文件
6. 可选：调用 db create 和 db seed
```

**关键代码示例**：
```python
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich.text import Text

async def setup_env_file() -> bool:
    """交互式配置 .env 文件"""
    # 读取 .env.example
    env_content = Path('.env.example').read_text()

    # 显示欢迎面板
    panel = Panel(Text("欢迎使用 Bastion 初始化向导"), title="atom init", border_style="cyan")
    console.print(panel)

    # 交互式配置
    db_type = Prompt.ask("数据库类型", choices=['mysql', 'postgresql'], default='mysql')
    db_host = Prompt.ask("数据库主机", default='127.0.0.1')
    db_port = Prompt.ask("数据库端口", default='3306' if db_type == 'mysql' else '5432')
    # ...

    # 替换配置项
    env_content = env_content.replace("MYSQL__HOST='127.0.0.1'", f"MYSQL__HOST='{db_host}'")
    # ...

    # 写入文件
    Path('.env').write_text(env_content, encoding='utf-8')
    console.print("[green]✓[/green] .env 文件创建成功")
```

#### 3. Run 命令 (`cli/commands/run.py`)

**职责**：
- 启动开发服务器
- 显示启动信息
- 支持热重载

**执行流程**：
```
1. 加载配置
2. 显示启动信息面板（版本、环境、端口、API 文档地址）
3. 使用 uvicorn 启动应用
4. 监控文件变化（如果启用热重载）
```

**关键代码示例**：
```python
import uvicorn
from rich.table import Table

async def run_server(host: str, port: int, reload: bool) -> None:
    """启动开发服务器"""
    # 加载配置
    from app.config.env import AppConfig

    # 显示启动信息
    table = Table(title=f"🚀 atom run - {AppConfig.name}")
    table.add_column("配置项", style="cyan")
    table.add_column("值", style="yellow")
    table.add_row("版本", AppConfig.version)
    table.add_row("环境", AppConfig.env)
    table.add_row("主机", f"{host}:{port}")
    table.add_row("API 文档", f"http://{host}:{port}/docs")
    console.print(table)

    # 启动 uvicorn
    uvicorn.run(
        app='app.server:app',
        host=host,
        port=port,
        reload=reload,
        log_level='info'
    )
```

#### 4. DB 命令组 (`cli/commands/db.py`)

**职责**：
- 数据库 CRUD 操作
- 数据库迁移
- 种子数据插入

**命令结构**：
```python
@cappa.command(help="数据库管理")
@dataclass
class Db:
    subcmd: cappa.Subcommands[DbCreate | DbDrop | DbReset | DbMigrate | DbSeed] = None
```

**子命令实现**：

##### DbCreate
```python
@cappa.command(help="创建数据库")
@dataclass
class DbCreate:
    async def __call__(self) -> None:
        from app.config.env import MysqlConfig
        from cli.utils.database import create_database

        console.print("[cyan]正在创建数据库...[/cyan]")
        if await create_database(MysqlConfig):
            console.print("[green]✓[/green] 数据库创建成功")
        else:
            console.print("[red]✗[/red] 数据库创建失败")
            raise cappa.Exit(code=1)
```

##### DbReset
```python
@cappa.command(help="重置数据库")
@dataclass
class DbReset:
    confirm: Annotated[bool, cappa.Arg(short='-y', help="跳过确认")]

    async def __call__(self) -> None:
        if not self.confirm:
            confirm = Confirm.ask("即将删除并重建数据库，确认继续吗？", default=False)
            if not confirm:
                console.print("[yellow]已取消操作[/yellow]")
                return

        # 执行 drop 和 create
        await DbDrop().__call__()
        await DbCreate().__call__()
```

#### 5. SQL 命令 (`cli/commands/sql.py`)

**职责**：
- 执行 SQL 脚本
- 支持事务
- 提供执行结果反馈

**关键代码示例**：
```python
@cappa.command(help="执行 SQL 脚本")
@dataclass
class Sql:
    file: Annotated[str, cappa.Arg(help="SQL 文件路径")]
    transaction: Annotated[bool, cappa.Arg(short='-t', default=True, help="在事务中执行")]

    async def __call__(self) -> None:
        from app.service.storage.mysql.engine import get_engine
        from sqlalchemy import text

        sql_content = Path(self.file).read_text(encoding='utf-8')

        console.print(f"[cyan]正在执行 SQL 脚本: {self.file}[/cyan]")

        async with get_engine().begin() as conn:
            await conn.execute(text(sql_content))

        console.print("[green]✓[/green] SQL 脚本执行成功")
```

## 与现有系统集成

### 配置系统集成

CLI 工具将复用现有的 `app/config/env.py` 配置系统：

```python
# 在 CLI 命令中导入配置
from app.config.env import AppConfig, MysqlConfig, LoggerConfig

# 使用配置
console.print(f"应用名称: {AppConfig.name}")
console.print(f"数据库: {MysqlConfig.database}")
```

### 数据库集成

CLI 工具将使用现有的数据库引擎和服务层：

```python
from app.service.storage.mysql.engine import get_engine
from sqlalchemy import text

async def create_database() -> bool:
    engine = get_engine()
    # 执行创建数据库的 SQL
    async with engine.connect() as conn:
        await conn.execute(text(f"CREATE DATABASE `{MysqlConfig.database}`"))
    return True
```

## 错误处理策略

### 错误分类
1. **配置错误** - 配置文件不存在或格式错误
2. **数据库错误** - 连接失败、SQL 执行失败
3. **文件操作错误** - 文件不存在、权限不足
4. **用户取消** - 用户中断交互式操作

### 错误处理模式
```python
try:
    # 执行操作
    await create_database()
except ConfigException as e:
    console.print(f"[red]配置错误: {e.message}[/red]")
    raise cappa.Exit(code=1)
except SQLAlchemyError as e:
    console.print(f"[red]数据库错误: {e}[/red]")
    raise cappa.Exit(code=1)
except Exception as e:
    console.print(f"[red]未知错误: {e}[/red]")
    raise cappa.Exit(code=1)
```

## 依赖管理

### 新增依赖（添加到 `backend/pyproject.toml`）

```toml
[project]
dependencies = [
    # 现有依赖...
    "cappa>=0.23.0",           # CLI 框架
    "rich>=13.7.0",            # 美观的控制台输出
]
```

### 复用现有依赖
- `pydantic-settings` - 配置管理
- `sqlalchemy` - 数据库操作
- `uvicorn` - 服务器启动
- `loguru` - 日志记录

## 性能考虑

1. **异步支持** - 所有数据库操作使用 async/await
2. **连接池** - 复用现有数据库连接池
3. **懒加载** - 延迟加载配置和数据库连接
4. **缓存** - 使用 `@lru_cache` 缓存配置（现有机制）

## 扩展性设计

### 添加新命令的步骤
1. 在 `cli/commands/` 下创建新命令文件
2. 使用 `@cappa.command` 装饰器定义命令
3. 在 `cli.py` 的 `AtomCLI.subcmd` 中注册新命令
4. 更新 `tasks.md` 测试清单

### 未来可能的扩展
- `atom test` - 运行测试套件
- `atom shell` - 启动 Python REPL（预加载应用上下文）
- `atom migrate` - 数据库迁移管理（使用 Alembic）
- `atom celery` - Celery 任务管理（未来）
- `atom redis` - Redis 缓存管理（未来）
- `atom workflow` - 工作流管理命令（未来）

## 安全考虑

1. **敏感信息保护** - 密码输入使用 `password=True` 隐藏显示
2. **配置验证** - 使用 Pydantic 验证配置项
3. **SQL 注入防护** - 使用 SQLAlchemy 参数化查询
4. **权限检查** - 执行危险操作前要求用户确认

## 测试策略

### 单元测试
- 测试每个命令的逻辑
- Mock 数据库连接和文件操作
- 验证错误处理

### 集成测试
- 测试完整的工作流程（如 init → db create → run）
- 使用测试数据库
- 验证配置文件生成

### 手动测试
- 在真实环境中测试每个命令
- 验证控制台输出格式
- 测试错误场景
