# GitHub Health Check

GitHub 仓库健康度分析平台。输入任意 GitHub 仓库 URL，自动分析技术栈、代码质量、安全性、工程规范，生成综合评分和招聘评估报告。

## 功能

- **仓库信息抓取** — 通过 GitHub API 获取 stars、forks、issues、PR 等社区指标
- **代码分析** — 技术栈识别、代码质量检测、安全漏洞扫描、工程规范评估
- **AI 深度分析** — 基于 DeepSeek 的项目能力评估、面试题生成、招聘建议
- **综合评分** — 从多维度计算 0-100 分的仓库成熟度评分
- **报告下载** — 生成 HTML 格式的完整分析报告，支持离线下载

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Tailwind CSS 4 + Vite 6 + React Query |
| 后端 | FastAPI + SQLAlchemy 2.0 (async) + Pydantic v2 |
| 数据库 | PostgreSQL (via asyncpg) |
| AI | DeepSeek API |
| 外部 API | GitHub REST API v3 |

## 项目结构

```
github-health-check/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/             # REST API 路由
│   │   ├── core/            # 配置、数据库、异常处理
│   │   ├── domains/         # 领域层 (task/github/analysis/scoring/report/ai_review)
│   │   └── workers/         # 流水线任务 (fetch_repo → analyze → score → report)
│   ├── tests/
│   ├── alembic/             # 数据库迁移
│   └── requirements.txt
├── frontend/                # React 前端
│   ├── src/
│   │   ├── pages/           # 页面组件
│   │   ├── components/      # 通用组件
│   │   ├── hooks/           # 自定义 Hooks (React Query)
│   │   ├── services/        # API 调用层
│   │   └── types/           # TypeScript 类型定义
│   └── vite.config.ts
└── docs/                    # 设计文档
```

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis (可选，目前使用 polling worker)

### 1. 克隆项目

```bash
git clone https://github.com/<your-username>/github-health-check.git
cd github-health-check
```

### 2. 配置环境变量

在 `backend/` 目录下创建 `.env` 文件：

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/gh_health
GITHUB_TOKEN=ghp_xxxxxxxxxxxx
AI_API_KEY=sk-xxxxxxxxxxxx
AI_MODEL=deepseek-chat
AI_API_BASE=https://api.deepseek.com
```

### 3. 初始化数据库

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
```

### 4. 启动后端

```bash
# 终端 1：启动 API 服务器
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8888

# 终端 2：启动 Worker（轮询模式）
cd backend
python run_worker.py --polling
```

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:5173`，API 请求自动代理到 `localhost:8888`。

### 6. 使用

1. 打开浏览器访问 `http://localhost:5173`
2. 输入 GitHub 仓库 URL（例如 `https://github.com/pallets/flask`）
3. 点击提交，Worker 自动执行流水线
4. 查看分析结果和评分报告

## 流水线

```
fetch_repo (10%) → analyze_code (15-70%) → generate_score (70-90%) → generate_report (90-100%)
```

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/tasks` | 创建分析任务 |
| GET | `/api/tasks` | 列出所有任务 |
| GET | `/api/tasks/{id}` | 查询任务状态 |
| GET | `/api/repositories/{task_id}` | 获取仓库数据 |
| GET | `/api/analysis/{task_id}` | 获取分析结果 |
| GET | `/api/score/{task_id}` | 获取评分 |
| GET | `/api/ai-review/{task_id}` | 获取 AI 评估 |
| GET | `/api/report/{task_id}` | 获取报告 (JSON) |
| GET | `/api/report/{task_id}/download` | 下载报告 (HTML) |
| GET | `/api/health` | 健康检查 |

## 运行测试

```bash
cd backend
python -m pytest tests/ -v
```

## 直接在命令行运行流水线

```bash
cd backend
python run_pipeline_direct.py https://github.com/pallets/flask
```

## License

MIT
