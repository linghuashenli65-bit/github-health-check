# GitHub Repository Health Check & AI Review — 系统设计文档

> **版本:** v1.0
> **创建日期:** 2026-06-02
> **技术栈:** Python FastAPI + React + PostgreSQL + Redis + ARQ

---

## 1. 产品愿景

帮助开发者、面试官、技术负责人通过一次仓库扫描，快速评估项目质量、工程成熟度、社区活跃度、AI工程化水平以及招聘竞争力，并获得可执行的优化建议。

---

## 2. 总体架构

```
Frontend (React + Vite + TanStack Query)
     │  REST API
     ▼
FastAPI (api/ 路由层)
     │
     ├── core/          (配置、数据库、Redis、日志)
     │
     ├── domains/       (领域逻辑)
     │   ├── task/      (任务编排)
     │   ├── github/    (GitHub API + Git Clone)
     │   ├── analysis/  (代码/安全/架构/AI分析)
     │   ├── scoring/   (评分引擎)
     │   ├── ai_review/ (面试官/招聘评价)
     │   └── report/    (PDF报告)
     │
     └── workers/       (ARQ 任务管道)
         └── tasks/
             ├── fetch_repo.py
             ├── analyze_code.py
             ├── analyze_security.py
             ├── analyze_ai.py
             ├── generate_score.py
             └── generate_report.py
```

### 数据流

```
用户提交URL
     ↓
URL 校验 → GitHub API 验证仓库存在
     ↓
创建 Task (status: pending)
     ↓
ARQ Worker Pipeline:
  fetch_repo    → FETCHING  (GitHub API + git clone)
  analyze_code  → ANALYZING (代码质量/安全/架构/AI)
  generate_score→ SCORING   (综合评分)
  generate_report→ REPORTING (PDF生成)
     ↓
COMPLETED
     ↓
FAILED (任意步骤失败)
```

---

## 3. 数据库模型

### Task — 任务管理

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID (PK) | 主键 |
| repo_url | String(512) | GitHub 仓库地址 |
| status | Enum | PENDING / FETCHING / ANALYZING / AI_REVIEWING / SCORING / REPORTING / COMPLETED / FAILED |
| progress | Integer (0-100) | 完成百分比 |
| current_step | String? | 当前步骤描述 |
| error_message | Text? | 失败原因 |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |
| previous_task_id | UUID? | 重试时指向原任务 |

### Repository — 仓库信息（Phase 2+）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID (PK) | 主键 |
| task_id | UUID (FK) | 关联任务 |
| owner | String | 仓库所有者 |
| name | String | 仓库名 |
| full_name | String | owner/name |
| description | Text | 仓库描述 |
| default_branch | String | 默认分支 |
| license | String? | 开源协议 |
| stars | Integer | Star 数 |
| forks | Integer | Fork 数 |
| watchers | Integer | Watch 数 |
| open_issues | Integer | Open Issues 数 |
| language | String? | 主要语言 |
| created_at | DateTime | 仓库创建时间 |
| updated_at | DateTime | 仓库更新时间 |
| fetched_at | DateTime | 数据拉取时间 |

---

## 4. API 设计

| 方法 | 路径 | 说明 | Phase |
|------|------|------|-------|
| POST | /api/tasks | 创建分析任务 | 1 |
| GET | /api/tasks/{id} | 查询任务状态 | 1 |
| GET | /api/tasks | 历史记录列表（分页） | 1 |
| POST | /api/tasks/{id}/retry | 重新分析 | 1 |
| GET | /api/tasks/{id}/report | 获取分析报告 | 2+ |
| GET | /api/repository/{id} | 获取仓库详情 | 2+ |
| GET | /api/analysis/{id} | 获取分析结果 | 2+ |
| GET | /api/score/{id} | 获取评分 | 2+ |
| GET | /api/ai-review/{id} | 获取AI评价 | 2+ |
| GET | /api/tasks/{id}/report/pdf | 导出PDF | 2+ |

---

## 5. 前端设计

### 路由

| 路由 | 页面 | 说明 | Phase |
|------|------|------|-------|
| / | HomePage | 首页：URL 输入 + 提交 | 1 |
| /tasks/:id | TaskDetailPage | 任务详情：状态 + 进度 | 1 |
| /history | HistoryPage | 历史记录列表 | 1 |
| /reports/:id | ReportPage | 完整分析报告 | 2+ |

### 组件树

```
App
├── HomePage
│   └── UrlInputForm
│       ├── GitHub URL 输入框
│       ├── 内联校验提示
│       └── 提交按钮
│
├── TaskDetailPage
│   ├── TaskStatusCard (仓库信息 + 状态标签)
│   ├── ProgressBar (进度百分比 + 当前步骤)
│   └── RetryButton (FAILED 状态显示)
│
└── HistoryPage
    └── HistoryList (时间倒序 + 分页)
```

### 技术选型

- **构建工具:** Vite
- **UI 框架:** React 18 + TypeScript
- **请求:** TanStack Query (React Query)
- **路由:** React Router v6
- **样式:** Tailwind CSS
- **图表 (Phase 2+):** Recharts
- **状态管理:** Zustand（可选，Phase 2+）

---

## 6. Phase 1 实现范围

### Epic 1：仓库导入与分析任务管理

**Feature：导入公开仓库**
- 支持 `github.com/{owner}/{repo}` 格式 URL
- 支持带分支参数 `github.com/{owner}/{repo}/tree/{branch}`
- GitHub API 验证仓库存在性
- 校验失败返回明确错误信息

**Feature：分析任务管理**
- 创建任务 → 返回 task_id → 跳转详情页
- 详情页显示实时状态和进度
- 失败任务可重试（创建新任务，保留旧记录）
- 任务状态流转：PENDING → FETCHING → ANALYZING → COMPLETED / FAILED

### Epic 13：报告与历史记录

**Feature：历史记录**
- 分页展示所有历史分析任务
- 支持再次查看详情
- 支持重新分析

### Worker Pipeline (Phase 1 Stub)

Phase 1 的 worker pipeline 使用模拟实现，各个步骤依次执行但只是模拟延迟，不做真实分析：

```
fetch_repo (stub) → sleep + 更新进度
analyze_code (stub) → sleep + 更新进度
generate_score (stub) → sleep + 更新进度
generate_report (stub) → sleep + 完成
```

真实分析逻辑在 Phase 2+ 中逐步替换。

---

## 7. Task 状态定义

```python
class TaskStatus(str, Enum):
    PENDING = "pending"          # 等待 Worker 调度
    FETCHING = "fetching"        # 获取仓库信息
    ANALYZING = "analyzing"      # 代码分析中
    AI_REVIEWING = "ai_reviewing"  # AI 评审中
    SCORING = "scoring"          # 评分计算中
    REPORTING = "reporting"      # 报告生成中
    COMPLETED = "completed"      # 完成
    FAILED = "failed"            # 失败
```

Phase 1 只用到：PENDING → FETCHING → ANALYZING → COMPLETED / FAILED

---

## 8. 项目阶段规划

| Phase | Epic | 内容 | 依赖 |
|-------|------|------|------|
| 1 | 1, 13 | 仓库导入 + 任务管理 + 历史记录 | 无 |
| 2 | 2 | 仓库概览 + 社区活跃度 (GitHub 数据) | Phase 1 |
| 3 | 4, 5 | 技术栈 + 工程规范分析 | Phase 1 |
| 4 | 6, 7 | 代码质量 + 安全风险 | Phase 3 (需要源码) |
| 5 | 8 | AI 项目专项分析 (RAG/Agent) | Phase 3 |
| 6 | 9, 10, 11 | 综合评分 + 面试官 + 招聘 | Phase 2-5 |
| 7 | 12 | 优化建议 | Phase 6 |
| 8 | 13 PDF | 报告 PDF 导出 | Phase 6 |

---

## 9. 错误处理规范

所有 API 错误统一返回格式：

```json
{
  "detail": {
    "code": "REPO_NOT_FOUND",
    "message": "仓库不存在，请检查 URL 是否正确",
    "params": { "repo_url": "https://github.com/owner/nonexistent" }
  }
}
```

错误码：
- `INVALID_URL` — URL 格式错误
- `REPO_NOT_FOUND` — 仓库不存在 (GitHub 404)
- `REPO_PRIVATE` — 私有仓库需要授权
- `TASK_NOT_FOUND` — 任务不存在
- `TASK_RETRY_NOT_ALLOWED` — 当前状态不允许重试
- `INTERNAL_ERROR` — 服务器内部错误

---

## 10. 测试策略

- **后端:** pytest + pytest-asyncio + httpx (TestClient)
- **数据库:** 测试用 SQLite 内存数据库 / testcontainers PostgreSQL
- **GitHub API:** 使用 responses/httpx-mock 模拟
- **前端:** Vitest + React Testing Library
- **BDD 风格:** pytest 使用 given-when-then 注释组织测试

---

## 11. 目录结构（完整项目）

```
github-health-check/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── redis.py
│   │   │   └── logging.py
│   │   ├── api/
│   │   │   ├── tasks.py
│   │   │   ├── reports.py
│   │   │   └── health.py
│   │   ├── domains/
│   │   │   ├── task/        (models, schemas, service, repository)
│   │   │   ├── github/      (models, schemas, service, parser, clone_service)
│   │   │   ├── analysis/    (models, schemas, code/security/architecture/ai analyzers)
│   │   │   ├── scoring/     (models, schemas, score_engine, score_rules)
│   │   │   ├── ai_review/   (interviewer, recruiter, summary)
│   │   │   └── report/      (models, pdf_generator)
│   │   └── workers/
│   │       ├── worker.py
│   │       └── tasks/
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_api/
│   │   └── test_domains/
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── alembic/
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── tests/
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── docker-compose.yml
├── Dockerfile
└── README.md
```
