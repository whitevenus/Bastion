# Change: 添加 atom 命令行工具

## Why

目前 Bastion 后端项目缺少统一的命令行工具（CLI），开发者需要手动执行多个步骤来启动服务、初始化数据库、执行 SQL 脚本等。这导致：
1. 新手开发者上手难度高，需要了解多个独立命令
2. 环境初始化流程繁琐，容易出错
3. 缺乏统一的项目管理入口
4. 与行业标准的 Python CLI 工具（如 Django 的 `manage.py`、FastAPI Best Architecture 的 `fba`）相比不够友好

参考 `fba` CLI 工具的设计，我们需要为 Bastion 创建一个现代化的、用户友好的命令行工具 `atom`，以简化开发流程、提高开发效率。

## What Changes

### 新增功能
创建 `backend/cli.py`，实现以下命令：

#### 核心命令
1. **`atom init`** - 项目初始化
   - 自动创建 `.env` 文件（基于 `.env.example`）
   - 交互式配置数据库连接信息（MySQL/PostgreSQL）
   - 可选：自动创建数据库和表结构

2. **`atom run`** - 启动开发服务器
   - 使用 uvicorn 启动 ASGI 应用
   - 支持热重载（开发模式）
   - 显示启动信息（版本、环境、端口、API 文档地址）
   - 支持 `--host`、`--port`、`--no-reload` 参数

3. **`atom db`** - 数据库管理
   - 子命令：
     - `atom db create` - 创建数据库
     - `atom db drop` - 删除数据库
     - `atom db reset` - 重置数据库（drop + create）
     - `atom db migrate` - 执行数据库迁移（SQL 脚本）
     - `atom db seed` - 插入种子数据

4. **`atom sql <file>`** - 执行 SQL 脚本
   - 支持事务执行
   - 支持批量执行
   - 提供执行结果反馈

5. **`atom version`** - 显示版本信息

#### 技术实现要点
- 使用 **cappa** 作为 CLI 框架（参考 `fba`）
- 使用 **rich** 提供美观的控制台输出（表格、面板、彩色文本）
- 使用 **pydantic-settings** 读取和管理配置
- 支持 MySQL 和 PostgreSQL 双数据库
- 与现有 `app/config/env.py` 配置系统无缝集成
- 遵循 Bastion 项目代码规范（snake_case 命名、异步数据库操作）

### 技术特性
- **交互式配置**：使用 `rich.prompt` 提供友好的交互式配置体验
- **美观输出**：使用 `rich.Panel`、`rich.Table` 展示结构化信息
- **错误处理**：清晰的错误提示和操作引导
- **命令补全**：支持命令行自动补全（可选）
- **帮助文档**：每个命令都有详细的 `--help` 说明

## Impact

### 影响的规范
- 新增 `atom-cli` 规范（定义 CLI 工具的行为和接口）

### 影响的代码
- **新增文件**：
  - `backend/cli.py` - 主 CLI 工具入口
  - `backend/cli/` - CLI 命令模块目录（可选，用于组织大型 CLI）
    - `commands/` - 各个命令的实现
    - `utils/` - CLI 工具函数

- **修改文件**：
  - `backend/.env.example` - 可能需要更新以支持 CLI 工具
  - `backend/pyproject.toml` - 添加新的依赖项（cappa、rich）

- **不受影响**：
  - 现有的 `app/` 目录结构保持不变
  - 现有的 `app/server.py` 和 `app/main.py` 继续作为 ASGI 应用入口
  - 现有的配置系统 `app/config/env.py` 保持不变，CLI 工具将复用现有配置

### 破坏性变更
- **无**：这是一个纯新增功能，不改变任何现有行为

### 后续依赖
- 此 CLI 工具将成为 Bastion 后端的主要管理入口
- 未来可以扩展更多命令（如 `atom test`、`atom shell`、`atom migrate` 等）
- 可能需要添加 Redis 管理命令（当引入 Redis 缓存时）
- 可能需要添加 Celery 管理命令（当引入任务队列时）

### 用户体验影响
- 大幅降低开发者上手难度
- 统一的开发工作流程
- 更友好的错误提示和操作引导
- 减少文档查阅需求（通过 `atom --help` 获取帮助）

## 与 fba CLI 的对比

### 采纳的设计
- CLI 框架：使用 cappa（声明式、类型安全）
- 美观输出：使用 rich（表格、面板、彩色文本）
- 交互式配置：使用 rich.prompt
- 命令结构：顶层命令 + 子命令（如 `atom db create`）
- 异步支持：支持异步数据库操作

### 简化的设计（适配 Bastion 项目）
- 不包含插件系统（Bastion 当前不需要插件机制）
- 不包含代码生成功能（Bastion 工作流设计器已提供可视化配置）
- 不包含 Celery/Flower 管理（ Bastion 暂未引入任务队列）
- 数据库支持：当前支持 MySQL 和 PostgreSQL，不包含其他数据库类型
- 服务器：使用 uvicorn（当前已使用），不使用 granian

### 差异原因
Bastion 项目的复杂度和需求与 FastAPI Best Architecture 项目不同：
- Bastion 是营销自动化平台，核心是工作流设计和执行
- FastAPI Best Architecture 是通用项目模板，功能更全面
- Bastion 当前处于早期阶段，不需要所有企业级功能
- 保持简洁性有助于快速开发和维护

## 实现计划

详细实现步骤见 `tasks.md`。
