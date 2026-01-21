# MA 自动化营销前端系统

基于 Vue 3 + Vite + LogicFlow 的营销自动化工作流设计器。

## 技术栈

- Vue 3 (Composition API / `<script setup>`)
- Vite
- Element Plus
- LogicFlow (@logicflow/core, @logicflow/extension)
- Pinia
- Vue Router (Web History 模式)
- vue-i18n
- Axios

## 环境要求

- Node.js v18+
- pnpm

## 快速开始

### 1. 安装依赖

```bash
cd frontend
pnpm install
```

### 2. 启动开发服务器

```bash
pnpm dev
```

开发服务器将在 `http://localhost:3000` 启动。

### 3. 构建生产版本

```bash
pnpm build
```

### 4. 预览生产构建

```bash
pnpm preview
```

## 项目结构

```
frontend/
├── src/
│   ├── api/              # API 接口封装
│   │   └── flow.js       # 工作流相关接口
│   ├── components/       # 组件
│   │   ├── NodePalette.vue        # 节点面板
│   │   ├── TriggerSelector.vue    # 触发器选择器
│   │   └── NodeConfigDrawer.vue    # 节点配置抽屉
│   ├── i18n/            # 国际化
│   │   ├── index.js
│   │   └── locales/
│   │       ├── zh-cn.json
│   │       └── en.json
│   ├── router/          # 路由配置
│   │   └── index.js
│   ├── stores/          # Pinia 状态管理
│   │   └── flowStore.js
│   ├── styles/          # 样式文件
│   │   └── main.scss
│   ├── utils/           # 工具函数
│   │   ├── request.js           # Axios 封装
│   │   └── logicflow-nodes.js   # LogicFlow 自定义节点
│   ├── views/           # 页面视图
│   │   ├── FlowList.vue         # 工作流列表页
│   │   └── FlowDesigner.vue     # 工作流设计器
│   ├── App.vue          # 根组件
│   └── main.js          # 入口文件
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## 功能特性

- ✅ 工作流列表页（`/flows`）
  - 展示工作流列表
  - 创建/编辑/删除工作流
  
- ✅ 工作流设计器（`/designer/:id`）
  - LogicFlow 画布编辑器
  - 引导式准入（触发器选择）
  - 节点面板（左侧）
  - 属性配置抽屉（右侧）
  - 小地图（右下角）
  
- ✅ 自定义节点
  - 圆角矩形样式
  - 图标 + 名称显示
  - 状态摘要显示
  - 底部连接点
  
- ✅ 连接约束
  - 起始节点不可删除
  - 起始节点禁止作为连接目标
  - 一个输出锚点不允许直接连接多个下游节点
  - 必须通过分群/分流节点实现分支
  
- ✅ 国际化支持
  - 中文（默认）
  - 英文

## 路由说明

- `/` - 重定向到 `/flows`
- `/flows` - 工作流列表页
- `/designer/:id` - 工作流设计器

## API 接口

所有 API 请求通过 `/api` 前缀代理到后端。

主要接口：
- `GET /api/v1/flows/entity` - 获取工作流列表
- `GET /api/v1/flows/entity/:id` - 获取工作流详情
- `PUT /api/v1/flows/entity/:id` - 保存工作流草稿
- `POST /api/v1/flows/entity/:id/publish` - 发布工作流

## 开发规范

- **主色调**: `#67C23A` (绿色)
- **样式规范**: 
  - 禁止使用 Tailwind CSS 等原子类 CSS 库
  - 仅使用 Element Plus 内置样式、CSS 变量及纯 CSS/SCSS
- **代码风格**: 
  - 使用 Composition API 和 `<script setup>` 语法
  - 组件命名使用 PascalCase
  - 文件命名使用 camelCase

## 注意事项

1. **节点数据格式**: 节点数据遵循 Tracardi/MA 工业标准结构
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

2. **Mock 数据**: `src/api/flow.js` 中的 `fetchNodes` 方法目前使用 Mock 数据，后续需要替换为真实接口。

3. **连接约束**: 系统实现了严格的连接约束，确保工作流的逻辑正确性。

## 后续扩展

- [ ] 节点拖拽功能
- [ ] 更多节点类型支持
- [ ] 工作流模板
- [ ] 工作流版本管理
- [ ] 用户认证和权限管理

