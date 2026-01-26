## 1. 准备工作

- [x] 1.1 确认当前绿色主题色的使用位置（通过 grep 搜索 `#67C23A`）
- [x] 1.2 确认 `main.scss` 中已定义的 CSS 变量（`--primary-color: #D46910`）
- [x] 1.3 备份当前的 MainLayout.vue 和 Home.vue 文件（可选，用于对比）

## 2. 更新左侧菜单主题色（MainLayout.vue）

- [x] 2.1 打开 `frontend/src/components/MainLayout.vue` 文件
- [x] 2.2 修改 Logo 图标颜色（第103行）：`color: #67C23A;` → `color: #D46910;`
- [x] 2.3 修改 Logo 文字渐变（第109行）：`background: linear-gradient(90deg, #67C23A, #85ce61);` → `background: linear-gradient(90deg, #D46910, #e57c35);`
- [x] 2.4 修改菜单项 hover 背景色（第130行）：`background-color: rgba(103, 194, 58, 0.15) !important;` → `background-color: rgba(212, 105, 16, 0.15) !important;`
- [x] 2.5 修改菜单项激活背景（第134行）：`background: linear-gradient(90deg, rgba(103, 194, 58, 0.25), rgba(103, 194, 58, 0.1)) !important;` → `background: linear-gradient(90deg, rgba(212, 105, 16, 0.25), rgba(212, 105, 16, 0.1)) !important;`
- [x] 2.6 修改菜单项激活文字颜色（第135行）：`color: #67C23A !important;` → `color: #D46910 !important;`
- [x] 2.7 修改菜单激活指示器颜色（第145行）：`background: #67C23A;` → `background: #D46910;`
- [x] 2.8 修改折叠按钮 hover 背景色（第173行）：`background: rgba(103, 194, 58, 0.2);` → `background: rgba(212, 105, 16, 0.2);`
- [x] 2.9 修改折叠按钮 hover 文字颜色（第174行）：`color: #67C23A;` → `color: #D46910;`

## 3. 更新首页主题色（Home.vue）

- [x] 3.1 打开 `frontend/src/views/Home.vue` 文件
- [x] 3.2 修改首页背景渐变（第131行）：`background: linear-gradient(135deg, #f8faf5 0%, #f0f5eb 100%);` → `background: linear-gradient(135deg, #fff9f5 0%, #fff0eb 100%);`
- [x] 3.3 修改 Circle-1 背景色（第184行）：`background: rgba(103, 194, 58, 0.1);` → `background: rgba(212, 105, 16, 0.1);`
- [x] 3.4 修改 Circle-2 背景色（第191行）：`background: rgba(103, 194, 58, 0.15);` → `background: rgba(212, 105, 16, 0.15);`
- [x] 3.5 修改 Circle-3 背景色（第198行）：`background: rgba(103, 194, 58, 0.25);` → `background: rgba(212, 105, 16, 0.25);`

## 4. 代码验证

- [x] 4.1 确保所有颜色值修改正确（使用正确的橙红色色值和透明度）
- [x] 4.2 确保颜色转换符合无障碍标准（对比度足够高）
- [x] 4.3 确保没有遗漏任何绿色主题色的使用（在 MainLayout.vue 和 Home.vue 中）
- [x] 4.4 确保代码格式保持一致（SCSS 语法、缩进等）

## 5. 视觉验证

- [x] 5.1 启动前端开发服务器：`cd frontend && pnpm dev`
- [x] 5.2 访问首页 `http://localhost:3000`，检查首页主题色是否已更新为橙红色
- [x] 5.3 检查左侧菜单的 Logo 颜色、文字颜色、菜单项 hover/激活状态颜色是否正确
- [x] 5.4 检查首页背景渐变、圆形动画背景是否正确
- [x] 5.5 测试菜单项的交互效果（hover、激活状态），确保颜色过渡平滑
- [x] 5.6 检查首页的统计卡片和快捷操作卡片是否与新的主题色协调

## 6. 文档更新

- [x] 6.1 确认 `frontend/README.md` 中的主题色说明需要更新（如果存在）
- [x] 6.2 确认 `project.md` 中的主题色规范保持一致（`#D46910` 橙红色）
- [x] 6.3 更新本提案的 tasks.md，将所有已完成的任务标记为 `- [x]`

## 7. 浏览器兼容性检查（可选）

- [x] 7.1 在不同浏览器中测试（Chrome、Firefox、Safari、Edge）
- [x] 7.2 检查颜色显示是否一致
- [x] 7.3 检查动画效果是否流畅

## 8. 响应式布局检查（可选）

- [x] 8.1 在不同屏幕尺寸下测试（桌面、平板、手机）
- [x] 8.2 检查颜色和布局是否正常
- [x] 8.3 检查折叠菜单后的颜色显示是否正确
