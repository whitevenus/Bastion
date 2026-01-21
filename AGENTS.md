# AGENTS.md

Agent coding guidelines for the Bastion project.

## Project Overview

Bastion is a marketing automation platform with a monorepo structure:
- **Frontend**: Vue 3 + Vite workflow designer
- **Backend**: FastAPI REST API with SQLAlchemy
- **Tracardi**: Integrated CDP engine (open-source)

## Build, Lint, Test Commands

### Frontend (Vue 3)
```bash
cd frontend
pnpm install              # Install dependencies
pnpm dev                  # Start dev server (http://localhost:3000)
pnpm build                # Build for production
pnpm preview              # Preview production build
```

### Backend (FastAPI)
```bash
cd backend
python app/main.py        # Start dev server (http://localhost:8000)
ruff check .             # Lint code (if ruff is installed)
ruff check --fix .       # Auto-fix lint issues
```

### Testing
- **No automated test suite** currently configured
- Manual testing through API docs: `http://localhost:8000/docs`

## Code Style Guidelines

### Frontend (Vue 3)

**File Naming**:
- Components: `PascalCase.vue` (e.g., `NodeConfigDrawer.vue`)
- Utility files: `camelCase.js` (e.g., `request.js`, `logicflow-nodes.js`)
- Views: `PascalCase.vue` (e.g., `FlowDesigner.vue`, `FlowList.vue`)

**Imports**:
- Use ES6 import statements
- Group imports: external libraries → internal modules → components
- Path alias `@/` points to `frontend/src/`

```javascript
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import EntryConditionConfig from '@/components/EntryConditionConfig.vue'
import { useFlowStore } from '@/stores/flowStore'
```

**Component Structure**:
- Use Composition API with `<script setup>` syntax
- Define reactive state with `ref()`, `computed()` for derived state
- Lifecycle hooks: `onMounted()`, `onBeforeUnmount()`
- Event handlers prefixed with `handle` (e.g., `handleSave`, `handleDelete`)

**State Management**:
- Use Pinia stores in `frontend/src/stores/`
- Store pattern: define store with `defineStore()`, return refs + actions
- Actions as plain functions (e.g., `setWorkflowId()`, `reset()`)

**Styling**:
- **FORBIDDEN**: Do NOT use Tailwind CSS or atomic class libraries
- Use Element Plus built-in components + CSS variables + pure SCSS
- Primary color: `#67C23A` (green)
- Scoped styles with `<style scoped lang="scss">`
- Deep selectors: `:deep(.el-component)`

**API Requests**:
- Use Axios instance from `frontend/src/utils/request.js`
- Response format: `{ code, msg, data, success, time }`
- Error handling via interceptor (shows ElMessage automatically)
- API prefix: `/api/v1`

**Error Handling**:
- HTTP errors caught by Axios interceptor (shows ElMessage)
- Business logic errors: wrap in try/catch, use `ElMessage.error()`
- Don't suppress errors silently

### Backend (FastAPI/Python)

**File Naming**:
- snake_case for all files (e.g., `flow_controller.py`, `workflow_service.py`)
- Controllers: `*_controller.py` (e.g., `flow_controller.py`)
- Services: `*_service.py` (e.g., `workflow_service.py`)
- Domain models: `domain/model_name.py`

**Imports**:
```python
from typing import Optional, List
from fastapi import APIRouter, HTTPException
from uuid import uuid4

# Local imports grouped together
from app.service.domain.flow import FlowRecord
from app.service.storage.mysql.service.workflow_service import WorkflowService
from app.utils.response_util import ResponseUtil
from app.utils.log_util import get_logger
```

**Linter**: Ruff
- Line length: 120 characters
- Target Python: 3.10 (codebase uses 3.12)
- Enabled rules: pycodestyle (E), Pyflakes (F)

**Architecture**:
- Controllers in `app/api/`: Handle HTTP requests/responses
- Services in `app/service/`: Business logic layer
- Domain models in `app/service/domain/`: Data structures (Pydantic)
- Storage layer in `app/service/storage/`: Database operations (SQLAlchemy)
- Utils in `app/utils/`: Helper functions

**Response Format**:
Use `ResponseUtil` class for standardized responses:
```python
from app.utils.response_util import ResponseUtil

# Success
return ResponseUtil.success(msg="操作成功", data={"id": flow_id})

# Failure
return ResponseUtil.failure(msg="操作失败")

# Custom error
raise HTTPException(status_code=404, detail="流程不存在")
```

**Error Handling**:
- Use `HTTPException` for API errors with status codes
- Custom exceptions in `app/exceptions/exception.py`
- Log errors with `logger = get_logger(__name__)`

**Database**:
- SQLAlchemy async patterns
- Services use async/await
- Connection pooling via `asyncmy` driver

### Naming Conventions

**Frontend**:
- Components: PascalCase (`MyComponent`)
- Variables/Functions: camelCase (`myFunction`, `myVariable`)
- Constants: UPPER_SNAKE_CASE (`API_TIMEOUT`)
- Files: camelCase for utilities, PascalCase for components

**Backend**:
- Functions/Variables: snake_case (`my_function`, `my_variable`)
- Classes: PascalCase (`MyClass`)
- Constants: UPPER_SNAKE_CASE (`MAX_RETRIES`)
- Files: snake_case (`my_module.py`)

### Internationalization

Frontend supports i18n via vue-i18n:
- Use `$t('key.path')` in templates
- Import `useI18n()` in script setup: `const { t } = useI18n()`
- Locale files in `frontend/src/i18n/locales/` (zh-cn.json, en.json)

### Canvas/Workflow Data Format

LogicFlow nodes follow Tracardi/MA industrial standard:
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

## Important Constraints

- **Frontend**: NO Tailwind CSS, NO TypeScript (use plain JS)
- **Backend**: NO type suppression (`as any`, `@ts-ignore` not applicable)
- **Backend**: Use Ruff for linting, fix issues before committing
- **Both**: Follow existing patterns - don't introduce new frameworks without discussion

## Running a Single Test

No automated test suite. Manual testing:
1. Start backend: `cd backend && python app/main.py`
2. Start frontend: `cd frontend && pnpm dev`
3. Access API docs: http://localhost:8000/docs
4. Test endpoints through Swagger UI or frontend UI
