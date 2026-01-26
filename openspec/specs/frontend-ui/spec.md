# frontend-ui Specification

## Purpose
TBD - created by archiving change update-frontend-theme-color. Update Purpose after archive.
## Requirements
### Requirement: 前端 UI 主题色规范

The frontend UI system MUST use orange-red color (`#D46910`) as the primary theme color to ensure visual consistency with the legacy system Dynames.Enterprise.Vue.

#### Scenario: 左侧菜单主题色
- **WHEN** 用户访问左侧菜单布局
- **THEN** 菜单的视觉元素应使用橙红色主题
- **AND** Logo 图标颜色应为 `#D46910`
- **AND** Logo 文字应使用橙红色渐变 `#D46910` → `#e57c35`
- **AND** 菜单项 hover 背景色应为 `rgba(212, 105, 16, 0.15)`
- **AND** 菜单项激活背景应为橙红色透明渐变 `rgba(212, 105, 16, 0.25) → rgba(212, 105, 16, 0.1)`
- **AND** 菜单项激活文字颜色应为 `#D46910`
- **AND** 菜单激活指示器颜色应为 `#D46910`
- **AND** 折叠按钮 hover 背景色应为 `rgba(212, 105, 16, 0.2)`
- **AND** 折叠按钮 hover 文字颜色应为 `#D46910`

#### Scenario: 首页主题色
- **WHEN** 用户访问首页
- **THEN** 首页的视觉元素应使用橙红色主题
- **AND** 首页背景应使用橙红色系渐变 `#fff9f5` → `#fff0eb`
- **AND** 欢迎区域的圆形动画背景应使用橙红色透明
- **AND** Circle-1 背景色应为 `rgba(212, 105, 16, 0.1)`
- **AND** Circle-2 背景色应为 `rgba(212, 105, 16, 0.15)`
- **AND** Circle-3 背景色应为 `rgba(212, 105, 16, 0.25)`

#### Scenario: CSS 变量定义
- **WHEN** 开发者查看全局样式文件 `main.scss`
- **THEN** 应定义主题色 CSS 变量 `--primary-color: #D46910`
- **AND** 应定义浅色主题色变量 `--primary-light: #e57c35`
- **AND** 应定义深色主题色变量 `--primary-dark: #c4430c`
- **AND** Element Plus 主色调组件应被覆盖为橙红色

#### Scenario: 无障碍标准
- **WHEN** 主题色应用于文本和背景
- **THEN** 颜色对比度应符合 WCAG 2.1 AA 级标准（至少 4.5:1）
- **AND** 确保橙色文字在白色背景上清晰可读
- **AND** 确保白色文字在橙色背景上清晰可读

