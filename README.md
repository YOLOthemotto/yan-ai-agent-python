# yan-ai-agent-python

这是 `yan-ai-agent` 的 Python 学习版本。项目使用 `uv` 管理 Python、虚拟环境和依赖，后续会用 LangChain 与 LangGraph 逐步复刻当前 Spring AI 项目的能力。

## Python 项目结构

这里使用 Python 社区常见的 `src` layout，同时保留 AI 应用特有的 `agents`、`graphs`、`tools`、`memory` 和 `prompts` 边界。Python 不要求照搬固定框架目录；只有行为确实需要时才增加新的模块。

| 文件或目录 | 作用 |
| --- | --- |
| `pyproject.toml` | 项目元数据、依赖、命令入口、测试和 lint 配置 |
| `uv.lock` | 锁定直接和间接依赖的精确版本，必须提交 |
| `.python-version` | 声明项目 Python 版本 |
| `.venv/` | uv 管理的项目虚拟环境，不提交 |
| `src/yan_ai_agent_python/` | 可安装的应用源码 |
| `tests/` | pytest 测试 |
| `.env` | 本机配置与密钥，不提交 |
| `.env.example` | 可提交的环境变量模板 |
| `alembic.ini` / `migrations/` | Alembic 数据库迁移配置与版本脚本 |
| `docker-compose.yml` | 本地学习基础设施，当前提供 Qdrant |
| `md/` | 学习规划和环境使用文档 |

前端是独立的 React + TypeScript + Vite 工程，位于：

```text
/Users/yancenxin/WebstormProjects/yan-ai-agent-frontend
```

应用包的职责划分：

- `main.py`：组合 FastAPI、Scalar 和应用生命周期，是进程入口
- `config.py`：使用 Pydantic Settings 读取环境变量
- `models.py`：分别创建 Chat 和 Embedding 模型；两者使用独立凭据
- `database.py`：SQLAlchemy 2.x 异步引擎、Session 和 ORM Base
- `api/`：HTTP 入口与路由；请求模型可按功能放在对应路由模块
- `agents/`：LangChain Agent 的组装与运行配置
- `graphs/`：LangGraph State、Node、Edge 和图的编译
- `tools/`：让 Agent 调用的受控能力
- `memory/`：会话状态、Checkpointer 和长期记忆
- `prompts/`：可复用 Prompt 模板
- `llm/`：OpenAI-compatible Responses API 客户端封装
- `services/`：不依赖 HTTP 的应用服务

这个结构有两个重要原则：

1. 模块按运行职责划分，而不是预先创建 Controller/Service/Repository 等空壳层次。
2. `api`、`agents`、`graphs` 是不同执行入口。HTTP 请求只进入 `api`；模型推理属于 `agents`；需要显式分支或状态控制时使用 `graphs`。

## 环境要求

- Python 由 `uv` 自动安装并管理，当前固定为 3.13
- uv 0.13+
- 尚未接入模型时不需要 API Key

## 初始化与运行

首次进入项目：

```bash
cd /Users/yancenxin/PycharmProjects/yan-ai-agent-python
uv sync
cp .env.example .env
```

运行 API：

```bash
uv run yan-ai-agent-python
```

访问：

- 健康检查：`http://127.0.0.1:8124/api/health`
- OpenAPI 文档：`http://127.0.0.1:8124/docs`
- 数据库健康检查：`http://127.0.0.1:8124/api/health/database`
- Responses API：`http://127.0.0.1:8124/api/v1/responses`

阶段一前后端链路、状态管理、错误恢复、Vite 代理和测试方法见
[`md/阶段一前端学习说明.md`](md/阶段一前端学习说明.md)。

调用非流式 Responses API：

```bash
curl --fail \
  -X POST http://127.0.0.1:8124/api/v1/responses \
  -H 'Content-Type: application/json' \
  -d '{
    "messages": [
      {"role": "user", "content": "请用一句话解释 RAG"}
    ]
  }'
```

该接口调用 OpenAI-compatible 服务的 Responses API，不使用
Chat Completions API。调用前需要在 `.env` 中配置 `OPENAI_API_KEY`、
`OPENAI_MODEL` 和可选的 `OPENAI_BASE_URL`。

启动前端：

```bash
cd /Users/yancenxin/WebstormProjects/yan-ai-agent-frontend
npm run dev
```

启动本地 Qdrant：

```bash
cd /Users/yancenxin/PycharmProjects/yan-ai-agent-python
docker compose up -d qdrant
curl --fail http://127.0.0.1:6333/readyz
```

Qdrant REST API 使用端口 `6333`，gRPC 使用端口 `6334`，Web Dashboard 地址为
`http://127.0.0.1:6333/dashboard`。完整说明见 `md/Qdrant Docker 使用指南.md`。

API 文档基于 Scalar。FastAPI 仍负责生成 OpenAPI JSON，Scalar 只负责把它渲染成可交互文档；原默认的 Swagger UI 和 ReDoc 已关闭。

## 常用命令

```bash
# 运行测试
uv run pytest

# 检查代码风格与 import 顺序
uv run ruff check .

# 检查 Python 3.13 依赖锁定状态
uv lock --check

# 自动格式化
uv run ruff format .

# 添加运行时依赖
uv add <package-name>

# 添加仅开发使用的依赖
uv add --dev <package-name>

# 检查数据库当前迁移版本
uv run alembic current

# 生成并应用迁移
uv run alembic revision --autogenerate -m "describe changes"
uv run alembic upgrade head
```

## Qdrant 本地数据

Qdrant 当前仅用于学习和后续 RAG 阶段准备，尚未接入 Python 应用。Compose 使用
named volume `qdrant-data` 持久化向量和集合配置，因此执行 `docker compose down`
不会删除数据；只有明确执行 `docker compose down -v` 才会删除该 volume。

## 数据库配置

当前数据库栈为：

- FastAPI：HTTP 应用
- SQLAlchemy 2.x：异步 Engine、Session 和 ORM
- Psycopg 3：SQLAlchemy 使用的 PostgreSQL asyncio 驱动
- Alembic：版本化数据库迁移

SQLAlchemy Engine 复用异步连接池，应用关闭时调用 `dispose()`。Alembic 与应用共用 `.env` 中的 `DATABASE_URL`，避免运行时和迁移连接到不同数据库。

本地 `.env` 已按原 Spring 项目的 Docker Compose 默认值准备，连接到：

```text
PostgreSQL: localhost:5432
Database: yan_ai_agent
User: yanai
```

生产环境不要继续使用示例密码，应通过部署平台的 Secret 管理注入 `DATABASE_URL`。`.env` 已被 Git 忽略，而 `.env.example` 只提供变量名和占位值。

## Chat 与 Embedding 接口隔离

普通对话模型和向量模型使用两组完全独立的配置：

```text
OPENAI_MODEL / OPENAI_BASE_URL / OPENAI_API_KEY
EMBEDDING_MODEL / EMBEDDING_BASE_URL / EMBEDDING_API_KEY
```

`models.py` 中的 `create_chat_model()` 只读取 `OPENAI_*`，`create_embedding_model()` 只读取 `EMBEDDING_*`。因此 Chat 使用的中转接口即使不支持向量模型，也不会被 Embedding 调用误用。

Chat 模型显式设置 `use_responses_api=True`，不会在 Chat Completions 和 Responses API 之间自动切换。推理强度和摘要分别通过 `OPENAI_REASONING_EFFORT`、`OPENAI_REASONING_SUMMARY` 配置。

不要使用系统 Python 或手工维护 `pip requirements.txt`；统一用 `uv add` 修改依赖，然后提交 `pyproject.toml` 和 `uv.lock`。

## 当前最小验证

`graphs/learning_graph.py` 提供了一个不调用大模型的 LangGraph 示例，用来验证“定义状态 → 添加节点 → 连接边 → 编译图 → 执行图”的完整路径。它不会发送网络请求，也不需要 `OPENAI_API_KEY`。

## AI 应用学习路线

建议按以下顺序逐步学习并实现，而不是一次搬运 Java 项目的代码：

1. 先理解配置、模型调用和结构化响应
2. 增加 LangChain Prompt 和最小 Agent
3. 用 LangGraph 表达显式状态与多节点流程
4. 增加 Tool Calling
5. 增加会话状态与 Checkpointer
6. 增加 RAG、Embedding 和 Vector Store
7. 最后加入可观测性、部署和评估

每完成一步都应同时补齐对应测试，避免只验证代码可以启动。
