# atom-cli Delta Specification

## ADDED Requirements

### Requirement: atom version 命令

The atom CLI SHALL provide a `version` command that displays the current version of the Bastion application.

#### Scenario: 显示版本信息
- **WHEN** developer runs `atom version`
- **THEN** the application version is displayed in the console
- **AND** the version format follows semantic versioning (e.g., "0.1.0")
- **AND** the output is formatted using rich library for美观显示

### Requirement: atom init 命令

The atom CLI SHALL provide an `init` command that initializes the project configuration.

#### Scenario: 交互式配置项目
- **WHEN** developer runs `atom init`
- **THEN** the CLI should prompt for database connection information
- **AND** the CLI should prompt for application port and debug mode settings
- **AND** the CLI should generate a secure random key for secrets (if required)
- **AND** the CLI should create a `.env` file based on `.env.example` template
- **AND** the CLI should replace placeholders with user-provided values
- **AND** the generated `.env` file format should be correct and loadable

#### Scenario: 读取 .env.example
- **WHEN** `atom init` is executed
- **THEN** the CLI should check if `.env.example` file exists
- **AND** the CLI should read the content of `.env.example`
- **AND** the CLI should display an error if `.env.example` is not found

### Requirement: atom run 命令

The atom CLI SHALL provide a `run` command that starts the development server using uvicorn.

#### Scenario: 启动开发服务器
- **WHEN** developer runs `atom run`
- **THEN** the CLI should display startup information including version, environment, port, and API documentation URL
- **AND** the startup information should be displayed in a formatted table using rich
- **AND** the ASGI application should start using uvicorn
- **AND** hot reload should be enabled by default in development mode
- **AND** the API documentation should be accessible at http://localhost:8000/docs

#### Scenario: 使用自定义参数启动服务器
- **WHEN** developer runs `atom run --host 0.0.0.0 --port 3000`
- **THEN** the server should bind to the specified host and port
- **AND** when `--no-reload` flag is provided, hot reload should be disabled

### Requirement: atom db 命令组

The atom CLI SHALL provide a `db` command group with subcommands for database management operations.

#### Scenario: 创建数据库
- **WHEN** developer runs `atom db create`
- **THEN** the CLI should connect to the database server using credentials from `.env`
- **AND** the CLI should create the database specified in the configuration
- **AND** the CLI should display a success message upon successful creation
- **AND** the CLI should display an error message if the database already exists or creation fails

#### Scenario: 删除数据库
- **WHEN** developer runs `atom db drop -y`
- **THEN** the CLI should display a confirmation prompt (unless `-y` flag is provided)
- **AND** after confirmation, the CLI should drop the database
- **AND** the CLI should display a success message upon successful deletion
- **AND** the CLI should display an error message if the database does not exist

#### Scenario: 重置数据库
- **WHEN** developer runs `atom db reset -y`
- **THEN** the CLI should display a confirmation prompt (unless `-y` flag is provided)
- **AND** after confirmation, the CLI should drop the database
- **AND** the CLI should then create a new database with the same name
- **AND** the CLI should display progress and results of both operations

#### Scenario: 执行数据库迁移
- **WHEN** developer runs `atom db migrate`
- **THEN** the CLI should find SQL migration scripts in the migration directory
- **AND** the CLI should execute migration scripts in the correct order
- **AND** the CLI should support transaction rollback on failure
- **AND** the CLI should display migration progress and results

#### Scenario: 插入种子数据
- **WHEN** developer runs `atom db seed`
- **THEN** the CLI should find seed data scripts in the seeds directory
- **AND** the CLI should execute seed data insertion scripts
- **AND** the CLI should display statistics of inserted records

### Requirement: atom sql 命令

The atom CLI SHALL provide a `sql` command that executes SQL scripts from specified files.

#### Scenario: 执行 SQL 脚本
- **WHEN** developer runs `atom sql /path/to/script.sql`
- **THEN** the CLI should read the SQL file from the specified path
- **AND** the CLI should parse and execute the SQL statements
- **AND** the CLI should display execution results
- **AND** the CLI should display an error message if the file does not exist

#### Scenario: 事务执行 SQL 脚本
- **WHEN** developer runs `atom sql /path/to/script.sql -t`
- **THEN** the CLI should execute all SQL statements within a transaction
- **AND** if any statement fails, the CLI should rollback all changes
- **AND** the CLI should display the error and indicate that rollback occurred

### Requirement: CLI 输出格式化

The atom CLI SHALL use the rich library to provide美观 and user-friendly console output.

#### Scenario: 格式化成功消息
- **WHEN** a command completes successfully
- **THEN** the CLI should display a formatted success message using rich
- **AND** the message should use appropriate colors (e.g., green for success)

#### Scenario: 格式化错误消息
- **WHEN** a command fails
- **THEN** the CLI should display a formatted error message using rich
- **AND** the message should use appropriate colors (e.g., red for errors)
- **AND** the error message should be clear and actionable

#### Scenario: 显示信息面板
- **WHEN** displaying structured information (e.g., startup info, version)
- **THEN** the CLI should use rich.Panel or rich.Table for organized display
- **AND** the output should be visually appealing and easy to read

### Requirement: 配置管理

The atom CLI SHALL integrate with the existing configuration system at `app/config/env.py`.

#### Scenario: 加载配置
- **WHEN** any atom command is executed
- **THEN** the CLI should load configuration from the `.env` file
- **THEN** the CLI should use the existing `app/config/env.py` configuration system
- **AND** missing or invalid configurations should trigger clear error messages

#### Scenario: 配置验证
- **WHEN** configuration is loaded
- **THEN** the CLI should validate required configuration items
- **AND** the CLI should check database connection settings
- **AND** the CLI should check application settings (port, debug mode, etc.)

### Requirement: 数据库支持

The atom CLI SHALL support both MySQL and PostgreSQL databases.

#### Scenario: MySQL 数据库操作
- **WHEN** database type is configured as MySQL
- **THEN** all db commands should use MySQL-specific connection and operations
- **AND** the CLI should handle MySQL-specific error messages

#### Scenario: PostgreSQL 数据库操作
- **WHEN** database type is configured as PostgreSQL
- **THEN** all db commands should use PostgreSQL-specific connection and operations
- **AND** the CLI should handle PostgreSQL-specific error messages

### Requirement: 帮助文档

The atom CLI SHALL provide comprehensive help documentation for all commands.

#### Scenario: 显示主帮助
- **WHEN** developer runs `atom --help`
- **THEN** the CLI should display available commands and their descriptions
- **AND** the output should be formatted using rich

#### Scenario: 显示命令帮助
- **WHEN** developer runs `atom <command> --help`
- **THEN** the CLI should display detailed usage information for the command
- **AND** the CLI should list all available options and arguments
- **AND** the CLI should provide examples for common use cases
