# Change: 更新前端首页和左侧菜单主题色

## Why

根据 `project.md` 第118行的规范要求，Bastion 前端项目的主色调应为 `#D46910`（橙红色），与旧系统 Dynames.Enterprise.Vue 保持一致。当前首页和左侧菜单仍使用绿色主题色（#67C23A），需要更新为橙红色以确保视觉统一和符合项目规范。

## What Changes

### 修改内容
- **更新左侧菜单主题色**（`frontend/src/components/MainLayout.vue`）：
  - Logo 图标颜色从绿色 `#67C23A` 改为橙红色 `#D46910`
  - Logo 文字渐变色从绿色系 `#67C23A` → `#85ce61` 改为橙红色系 `#D46910` → `#e57c35`
  - 菜单项 hover 背景色从绿色透明 `rgba(103, 194, 58, 0.15)` 改为橙红色透明 `rgba(212, 105, 16, 0.15)`
  - 菜单项激活背景从绿色透明渐变 `rgba(103, 194, 58, 0.25) → rgba(103, 194, 58, 0.1)` 改为橙红色透明渐变 `rgba(212, 105, 16, 0.25) → rgba(212, 105, 16, 0.1)`
  - 菜单项激活文字颜色从绿色 `#67C23A` 改为橙红色 `#D46910`
  - 菜单激活指示器颜色从绿色 `#67C23A` 改为橙红色 `#D46910`
  - 折叠按钮 hover 背景色从绿色透明 `rgba(103, 194, 58, 0.2)` 改为橙红色透明 `rgba(212, 105, 16, 0.2)`
  - 折叠按钮 hover 文字颜色从绿色 `#67C23A` 改为橙红色 `#D46910`

- **更新首页主题色**（`frontend/src/views/Home.vue`）：
  - 首页背景渐变从绿色系 `#f8faf5` → `#f0f5eb` 改为橙红色系 `#fff9f5` → `#fff0eb`
  - 欢迎区域圆形动画背景从绿色透明改为橙红色透明：
    - Circle-1: `rgba(103, 194, 58, 0.1)` → `rgba(212, 105, 16, 0.1)`
    - Circle-2: `rgba(103, 194, 58, 0.15)` → `rgba(212, 105, 16, 0.15)`
    - Circle-3: `rgba(103, 194, 58, 0.25)` → `rgba(212, 105, 16, 0.25)`

### 技术要点
- 使用 CSS 变量 `var(--primary-color)` 替代硬编码颜色值（`main.scss` 中已定义）
- 保持现有的视觉效果和交互体验（透明度、渐变、动画等）
- 确保修改后的颜色符合无障碍标准（对比度）
- 遵循 `AGENTS.md` 中的代码风格要求（使用 SCSS、 scoped 样式）

### 不修改的内容
- `main.scss` 中已定义的 CSS 变量（已经是正确的主题色）
- Element Plus 组件的全局主题覆盖（已经是正确的主题色）
- 其他页面和组件的样式（本次仅针对首页和左侧菜单）

## Impact

### 影响的规范
- 当前没有活跃的 UI 规范，这是一个样式改进

### 影响的代码
- **修改文件**：
  - `frontend/src/components/MainLayout.vue`（左侧菜单布局组件）
  - `frontend/src/views/Home.vue`（首页视图组件）

- **不受影响**：
  - `frontend/src/styles/main.scss`（已定义正确的 CSS 变量）
  - `frontend/src/utils/logicflow-nodes.js`（工作流节点样式，本次不修改）
  - `frontend/src/components/AudienceConfig.vue`（人群配置组件，本次不修改）
  - `frontend/src/components/EntryConditionConfig.vue`（进入条件配置组件，本次不修改）
  - `frontend/src/views/FlowDesigner.vue`（工作流设计器，本次不修改）

### 破坏性变更
- **无**：这是纯样式更新，不影响功能和 API

### 后续依赖
- 此变更为后续其他页面的主题色统一提供参考
- 未来可能需要更新其他使用绿色主题色的组件（如 `logicflow-nodes.js`、`AudienceConfig.vue`、`EntryConditionConfig.vue`、`FlowDesigner.vue`）
- 未来可能需要添加更完整的主题配置系统（如 CSS 变量的统一管理）

### 用户体验影响
- 首页和左侧菜单的视觉风格从绿色系变为橙红色系
- 用户可能需要适应新的主题色
- 建议在变更说明中强调主题色变更的原因（与旧系统保持一致）
