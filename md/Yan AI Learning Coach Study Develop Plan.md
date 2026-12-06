# 个人 AI 学习教练 Agent：完整开发规划

> 项目代号：Yan AI Learning Coach  
> 项目定位：一个能够回答问题、管理个人知识库、制定学习计划、检查学习成果，并逐步具备任务执行能力的个人 AI 学习教练。  
> 开发方式：Vibe Coding + 人工理解、审查和验收。  
> 核心原则：**先做出一个可靠的 AI 对话闭环，再逐阶段引入 RAG、Tools、Agent、Memory 和 Multi-Agent。**

---

## 0. 项目目标与开发原则

### 0.1 项目要解决的问题

用户在学习 Java、Python、Go、数据库、AI 应用开发等技术时，经常会遇到以下问题：

- 技术资料分散在 PDF、Markdown、网页和代码仓库中，不方便统一检索。
- 普通聊天机器人不了解自己的学习背景和历史学习进度。
- 学习计划制定后缺少持续跟进，也无法根据掌握程度调整。
- 复习、出题、错题记录和薄弱知识点分析需要手工完成。
- AI 回答有时不准确，缺少资料来源、过程记录和质量评估。

本项目希望把这些能力整合到一个应用中，逐步从“AI 聊天工具”成长为“可以使用个人知识、理解学习上下文并执行学习任务的 Agent”。

### 0.2 最终产品能力

| 模块 | 最终能力 | 引入阶段 |
|---|---|---|
| AI 对话 | 多轮对话、流式输出、Markdown、代码高亮 | 阶段 1–2 |
| 会话管理 | 创建、切换、重命名、删除、历史消息 | 阶段 3 |
| 学习资料库 | 上传、解析、切片、向量化、检索、引用 | 阶段 5 |
| 学习计划 | 创建学习目标、拆分每日任务、跟踪进度 | 阶段 6 |
| 工具调用 | 查询计划、创建任务、记录错题等 | 阶段 7 |
| Agent 工作流 | 根据请求选择步骤和工具、处理多步任务 | 阶段 8 |
| 记忆 | 记住用户确认的学习偏好、进度和薄弱点 | 阶段 9 |
| 测验与复习 | 自动出题、批改、错题记录、间隔复习 | 阶段 10 |
| MCP | 连接外部工具或将本项目能力暴露为 MCP Server | 阶段 11 |
| 多 Agent | 规划、教学、测验、资料研究等角色协作 | 阶段 12（选做） |
| 评估与观测 | 追踪模型调用、Token、耗时、检索质量和回答质量 | 阶段 13 |

### 0.3 开发原则

1. **阶段交付**：一次只开发一个阶段或一个小功能，不允许 AI 编码工具一次性生成整个项目。
2. **先简单后抽象**：先完成业务闭环，发现重复和复杂度后再抽象，不提前设计过度复杂的架构。
3. **先理解 API，再使用框架**：先理解模型调用、消息、流式输出、工具调用和检索的基本原理，再逐步引入 LangChain / LangGraph。
4. **模型与业务解耦**：模型供应商、模型名称、API Base URL、密钥都通过配置管理，不写死在业务代码中。
5. **先单 Agent，再多 Agent**：多 Agent 是后期扩展，不是项目起点。
6. **数据可信**：RAG 答案应提供来源；没有检索到依据时要明确说明，不可以伪造引用。
7. **最小权限**：Agent 工具只开放明确允许的操作；涉及删除、覆盖、外部发送等动作时必须确认。
8. **可测试、可回滚**：每个功能都应有验收步骤和测试；改动前保证 Git 状态清楚。
9. **Vibe Coding 不等于不看代码**：AI 可以编写代码，但开发者必须理解改动范围、数据流、异常处理和安全影响。

### 0.4 本项目第一阶段不做什么

第一阶段不做：

- 注册登录、多租户、复杂 RBAC。
- RAG、向量数据库、文件解析。
- LangGraph、多 Agent、MCP。
- 自动联网搜索和任意代码执行。
- Redis、消息队列、微服务拆分。
- 复杂计费、模型市场和多模型路由。

这些能力会在后续阶段按实际需要加入。

---

## 1. 技术选型

### 1.1 推荐技术栈

| 层次 | 技术 | 用途 | 何时引入 |
|---|---|---|---|
| 前端 | React + TypeScript | 页面和交互 | 阶段 1 |
| 前端构建 | Vite | 本地开发和构建 | 阶段 1 |
| 路由 | React Router | 页面路由 | 页面超过一个时 |
| UI | shadcn/ui + Tailwind CSS | 基础组件和样式 | 阶段 1，按需 |
| 服务端状态 | TanStack Query | 请求、缓存、重试、失效 | 阶段 3 |
| 客户端状态 | React state；必要时 Zustand | 轻量 UI 状态 | Zustand 后置 |
| 后端 | Python + FastAPI | REST API、SSE、业务服务 | 阶段 1 |
| Python 环境 | uv | Python 版本、依赖和锁文件管理 | 立即使用 |
| 数据校验 | Pydantic | 请求、响应和配置校验 | 阶段 1 |
| ORM | SQLAlchemy 2.x（或沿用现有数据访问方案） | 关系数据访问 | 阶段 3 |
| 数据库迁移 | Alembic | 表结构版本管理 | 阶段 3 |
| 关系数据库 | PostgreSQL | 用户、会话、消息、计划、任务 | 阶段 3 |
| LLM 接入 | 模型官方 SDK / OpenAI-compatible SDK | 模型调用 | 阶段 1 |
| LLM 应用框架 | LangChain | Prompt、模型、输出解析、Retriever、Tools 集成 | 阶段 4–7 |
| Agent 工作流 | LangGraph | 有状态、多步骤、可暂停的工作流 | 阶段 8 |
| 向量数据库 | Qdrant | 文档向量和语义检索 | 阶段 0 准备运行环境，阶段 5 接入应用 |
| 缓存 | Redis | 缓存、分布式状态、限流或任务队列 | 有实际需求后 |
| 观测评估 | LangSmith 或 OpenTelemetry 方案 | Trace、评估和调试 | 阶段 13 |
| 部署 | Docker Compose | 本地依赖和部署 | 阶段 3 起逐步加入 |

### 1.2 重要选型说明

- **React**：本项目使用 React + TypeScript。你已经接触过 Vue，可以把本项目作为学习 React 的实战项目。
- **FastAPI**：负责 HTTP API、SSE、参数校验和业务编排。AI 的复杂工作流放在独立的 `ai` / `agents` 模块中，不要把所有逻辑塞进路由函数。
- **先使用模型 SDK**：阶段 1 直接完成一次模型调用，理解 messages、role、temperature、token、错误和流式响应。确认需要统一抽象后再引入 LangChain。
- **LangChain 与 LangGraph 不要混为一谈**：LangChain 更偏模型、Prompt、工具和检索等组件集成；LangGraph 用于构建有状态、可分支、可恢复的 Agent 工作流。
- **PostgreSQL 与 Qdrant 各司其职**：PostgreSQL 保存业务数据；Qdrant 保存向量和检索所需的 Payload。不要把所有数据都塞进向量数据库。
- **Redis 不必提前加入**：单机学习项目的第一版通常不需要 Redis。出现缓存、分布式任务或跨进程状态需求时再引入。
- **先单体模块化**：前后端分离即可，后端先做模块化单体，不要一开始拆微服务。

### 1.3 Python 版本策略

当前项目固定使用 Python 3.13，并通过 `.python-version`、`pyproject.toml` 的 `requires-python`、`uv.lock` 和 Ruff 的 `target-version = "py313"` 保持一致。开发机的系统 `python3` 可以是其他版本，但项目命令必须通过 `uv run` 执行，避免误用系统解释器。

1. 查看 `../pyproject.toml` 的 `requires-python`。
2. 通过 `uv python find 3.13` 和 `uv run python --version` 确认项目解释器。
3. 用 `uv lock --check` 和 `uv sync` 验证依赖能否解析、安装。
4. 分别验证已加入的 FastAPI、Pydantic、数据库驱动、模型 SDK 和 LangChain/LangGraph 能否正常导入及运行。
5. 对核心功能执行测试，而不只是确认安装成功。

**原则：Python 版本由整个依赖组合决定，不由单个框架决定。** 当前选择 Python 3.13；增加依赖时必须确认其支持 Python 3.13，并用锁文件和测试确认可复现。

---

## 2. 总体架构

### 2.1 逻辑架构

```text
┌──────────────────────────────────────────────────────────┐
│                       React 前端                          │
│ Chat UI │ 会话列表 │ 知识库 │ 学习计划 │ 学习记录 │ 设置   │
└────────────────────────────┬─────────────────────────────┘
                             │ HTTP / SSE
┌────────────────────────────▼─────────────────────────────┐
│                       FastAPI                              │
│ API Routes │ 参数校验 │ 认证(后期) │ 异常处理 │ SSE        │
├──────────────────────────────────────────────────────────┤
│                       Application                          │
│ Chat Service │ Conversation Service │ Study Service        │
├──────────────────────────────────────────────────────────┤
│                       AI Layer                              │
│ Model Client │ Prompt │ RAG │ Tools │ LangGraph │ Memory   │
├─────────────────────────────┬────────────────────────────┤
│ PostgreSQL                  │ Qdrant（阶段 5 接入应用）    │
│ 用户/会话/消息/任务/记录      │ 文档向量/元数据/检索         │
└─────────────────────────────┴────────────────────────────┘
```

### 2.2 核心请求流程

第一阶段的简单对话流程：

```text
React 输入问题
   ↓
POST /api/v1/responses
   ↓
FastAPI 校验请求
   ↓
Chat Service 组装 messages
   ↓
Model Client 调用大模型
   ↓
返回 AI 回复
   ↓
React 展示回复
```

后续增加 RAG 后：

```text
用户问题
   ↓
问题预处理
   ↓
Embedding
   ↓
Qdrant 相似度检索
   ↓
整理相关文本片段和来源
   ↓
拼装 Prompt + 用户问题 + 检索内容
   ↓
LLM 生成回答
   ↓
返回回答和引用来源
```

后续增加 Agent 后：

```text
用户请求
   ↓
Agent State 初始化
   ↓
判断意图 / 选择下一步
   ├── 直接回答
   ├── 检索知识库
   ├── 调用学习计划工具
   ├── 创建学习任务（必要时等待确认）
   └── 进入多步骤工作流
   ↓
汇总结果
   ↓
保存会话和执行记录
   ↓
返回前端
```

### 2.3 推荐目录结构

以下结构是目标结构，不要求一次性创建所有目录。应根据现有项目实际情况逐步调整。若当前 Python 项目已经采用 `../src/yan_ai_agent_python` 结构，优先保留，不要为了匹配示例而进行大规模搬迁。

当前前后端工程分开放置：后端位于 `PycharmProjects/yan-ai-agent-python`，前端位于 `/Users/yancenxin/WebstormProjects/yan-ai-agent-frontend`。两者仍按下面的逻辑结构协作，不为了目录整洁复制或移动现有后端代码。

```text
yan-ai-learning-coach/
├── frontend/                       # React + TypeScript
│   ├── src/
│   │   ├── app/                    # 应用入口、路由、全局 Provider
│   │   ├── components/             # 通用组件
│   │   ├── features/
│   │   │   ├── chat/               # 聊天页面和组件
│   │   │   ├── conversations/      # 会话管理
│   │   │   ├── knowledge/           # 知识库
│   │   │   ├── study-plans/          # 学习计划
│   │   │   └── review/              # 测验和复习
│   │   ├── hooks/                  # 通用 Hooks
│   │   ├── lib/                    # API Client、工具方法
│   │   ├── types/                  # TypeScript 类型
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                        # Python + FastAPI
│   ├── pyproject.toml
│   ├── uv.lock
│   └── src/yan_ai_agent_python/
│       ├── main.py                 # FastAPI 应用入口
│       ├── config/                 # Settings、环境变量
│       ├── api/
│       │   ├── routes/              # HTTP 路由
│       │   └── schemas/             # API 请求和响应模型
│       ├── core/                    # 日志、异常、安全、通用配置
│       ├── database/                # 数据库连接、Session、迁移适配
│       ├── models/                  # ORM 模型
│       ├── repositories/            # 数据访问
│       ├── services/                # 应用业务服务
│       ├── ai/
│       │   ├── providers/            # 模型供应商适配
│       │   ├── prompts/              # Prompt 模板
│       │   ├── rag/                  # RAG 流程
│       │   ├── tools/                # Agent 工具
│       │   ├── agents/               # Agent / LangGraph
│       │   └── memory/               # 记忆读写和整理
│       └── workers/                  # 后台任务（后期）
│
├── infra/
│   ├── docker/                      # Dockerfile 等
│   └── qdrant/                      # Qdrant 配置（按需拆分）
├── docs/
│   ├── requirements.md              # 需求范围
│   ├── architecture.md              # 架构说明
│   ├── api.md                       # API 约定
│   └── decisions/                   # 技术决策记录 ADR
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 3. 分阶段开发路线

> 每个阶段完成后再进入下一阶段。每个阶段的“验收标准”必须通过，才算完成。阶段不按日历硬性推进，按理解程度和完成质量推进。

## 阶段 0：项目基线与开发环境

**目标：** 明确现有代码状态，建立可持续开发的工程基线。

### 任务

- [x] 检查当前 Git 分支、工作区状态和远端分支是否同步。
- [x] 确认当前 Python 项目目录、启动命令、健康检查接口和现有依赖。
- [x] 确认前端是否已有项目；没有则初始化 React + TypeScript + Vite。
- [x] 使用 Docker Compose 启动 Qdrant，并在 `md/` 中准备运行、验证和清理文档。
- [x] 统一 `../.env.example`，只放变量名和示例，不提交真实密钥。
- [x] 确认前后端本地启动方式和端口。
- [x] 增加基础 README，写清依赖、启动命令和环境变量。
- [x] 运行现有测试，记录当前基线。

### 建议环境变量

```dotenv
APP_ENV=local
APP_HOST=127.0.0.1
APP_PORT=8000

# LLM
LLM_PROVIDER=openai_compatible
LLM_BASE_URL=
LLM_API_KEY=
LLM_MODEL=
LLM_TIMEOUT_SECONDS=60

# Database（阶段 3 使用）
DATABASE_URL=

# Qdrant（阶段 0 准备环境，阶段 5 接入应用）
QDRANT_URL=
QDRANT_GRPC_URL=
QDRANT_API_KEY=
QDRANT_COLLECTION=learning_documents
```

不要把真实 API Key 放入 Git、前端环境变量、截图、日志或 Prompt。前端只允许访问后端 API，不能直接携带模型 API Key 请求模型服务。

### 验收标准

- [x] 后端能够在本地启动，健康检查返回成功。
- [x] 前端能够启动并访问一个空白应用页面。
- [x] Qdrant 容器可启动，`/readyz` 健康检查返回成功。
- [x] 前后端目录和启动命令清晰。
- [x] `../.env.example` 不含任何真实密钥。
- [x] 现有测试可运行，或明确记录原有失败项。

### Vibe Coding 任务提示词

```text
请先检查当前仓库，不要直接修改代码。
告诉我当前项目结构、Python 版本、依赖管理方式、FastAPI 启动入口、已有路由、配置加载方式和测试情况。
我准备逐步开发个人 AI 学习教练 Agent。
请先给出最小改造建议，优先复用现有代码，不要一次性创建未来阶段的模块，不要引入当前阶段不需要的依赖。
在我确认方案后，再按小步骤修改。
```

---

## 阶段 1：最小 AI 对话闭环

**目标：** 用户在 React 页面输入问题，FastAPI 调用一个大模型，并将回复展示出来。

**本阶段先不做 Agent。** 先把普通 LLM 对话跑通，理解模型调用的基本过程。

### 后端任务

- [x] 增加 LLM 配置读取：Provider、Base URL、API Key、模型名、超时时间。
- [x] 封装最小 `LLMClient`，不要在 API 路由中直接写供应商 SDK 调用。
- [x] 设计统一的消息结构：`system`、`user`、`assistant`。
- [x] 实现 `ChatService`，负责组装 Prompt 和调用模型。
- [x] 增加 `POST /api/v1/responses`。
- [x] 增加参数校验、超时处理、模型服务异常处理。
- [x] 响应中返回 `request_id`，方便定位日志。

### 前端任务

- [x] 创建简洁的聊天页面。
- [x] 展示用户消息和 AI 消息。
- [x] 实现输入框、发送按钮、Enter 发送、Shift + Enter 换行。
- [x] 发送时显示 loading，禁止重复提交。
- [x] 处理空消息、网络异常和模型错误。
- [x] 页面先采用单会话临时状态，不急于持久化。

### API 初始约定

请求：

```json
{
  "messages": [
    { "role": "user", "content": "你好，请介绍一下 RAG。" }
  ]
}
```

响应：

```json
{
  "request_id": "req_xxx",
  "message": {
    "role": "assistant",
    "content": "RAG 是检索增强生成……"
  }
}
```

实际实现时由 Pydantic 定义请求和响应模型，不要在业务代码中到处使用无约束字典。

### 验收标准

- [x] 在浏览器输入问题，能够收到真实模型回复（已完成手工验证）。
- [x] API Key 只存在后端。
- [x] 更换模型名或 Base URL 不需要修改业务代码。
- [x] 模型超时、无效密钥、网络异常时有可读错误提示。
- [x] 前端不会因请求失败而卡在 loading 状态。

### 学习重点

理解 HTTP 请求链路、模型消息格式、Prompt、Token、模型参数、异常处理和配置管理。

### 阶段 1 之后的 LangChain 迁移边界

阶段 1 使用模型官方 SDK 是刻意选择，目的是先理解 Responses API、消息、超时、
鉴权失败和原始响应。后续不需要为了“使用 LangChain”而重写 FastAPI Route 或前端。

建议按以下顺序逐步演进：

1. 阶段 2–3 继续复用当前 SDK、`LLMClient` 和应用响应契约，先完成流式输出与会话持久化。
2. 阶段 4 引入 LangChain 的模型与 Prompt 抽象时，优先只替换 `LLMClient` 内部实现；
   `ChatService`、Pydantic Schema 和 `/api/v1/responses` 对外契约保持不变。
3. 阶段 5–7 再使用 LangChain 提供的 Retriever、向量存储、结构化输出和 Tools 集成。
4. 阶段 8 需要显式状态、分支或可恢复工作流时引入 LangGraph。

LangChain 不会消灭底层模型 SDK。`ChatOpenAI` 这类 LangChain 集成仍会通过相应供应商
SDK 访问模型。这里引入 LangChain 的价值是减少 Prompt、Retriever、Tools 和结构化输出等
组件之间的胶水代码，而不是简单地把一次模型调用换成另一个 API。

### Vibe Coding 任务提示词

```text
现在只实现阶段 1：最小 AI 对话闭环。
请先阅读当前项目结构和已有实现，再给出需要新增/修改的文件列表与设计说明。
后端使用 FastAPI，前端使用 React + TypeScript + Vite。
请封装独立的 LLMClient 和 ChatService，API 路由只负责参数校验和调用 Service。
模型供应商、Base URL、API Key、模型名称从后端环境配置读取。
暂时不要引入 LangChain、LangGraph、数据库、Redis、RAG 或 Agent。
完成后给出启动方式、curl 测试、前端手工验收步骤和新增测试。
```

---

## 阶段 2：流式输出与聊天体验

**目标：** 让 AI 回复像常见 AI 聊天产品一样逐步显示，而不是等待完整答案。

### 后端任务

- [ ] 了解 HTTP Streaming 与 SSE 的区别和适用方式。
- [ ] 实现 `POST /api/v1/responses/stream`，采用 SSE 返回事件。
- [ ] 将模型流式输出转换成统一的应用事件，不把供应商 SDK 的原始事件直接暴露给前端。
- [ ] 定义 `start`、`delta`、`completed`、`error` 等事件。
- [ ] 处理客户端断开连接，尽可能取消上游模型请求。
- [ ] 处理模型中途异常、空事件和连接关闭。

### 推荐 SSE 事件结构

```text
event: message_start
data: {"request_id":"req_xxx"}

event: message_delta
data: {"content":"RAG 是"}

event: message_delta
data: {"content":"一种检索增强生成技术。"}

event: message_completed
data: {"finish_reason":"stop"}
```

发生错误时：

```text
event: message_error
data: {"code":"MODEL_TIMEOUT","message":"模型响应超时"}
```

事件名和 JSON 字段由后端统一定义，并写入 `docs/api.md`。如果未来要传递 Agent 工具状态，可以增加独立事件类型，不要把工具执行日志混进普通文本 delta。

### 前端任务

- [ ] 使用 `fetch` + `ReadableStream` 处理 POST SSE，或采用支持 POST 流式读取的客户端实现。
- [ ] 正确处理分块边界：一个 SSE 事件可能跨多个网络 Chunk。
- [ ] 实现逐字/逐片段更新消息内容。
- [ ] 支持停止生成（AbortController）。
- [ ] 支持 Markdown 渲染、代码块和代码高亮。
- [ ] 对 Markdown 渲染做安全处理，避免不可信 HTML 注入。
- [ ] 处理重新发送、请求失败和页面切换等边界情况。

### 验收标准

- [ ] AI 回复可持续流式显示。
- [ ] 连续快速发送不会把两次回复混在一起。
- [ ] 用户点击停止后，前端停止接收，后端尽可能取消上游请求。
- [ ] 网络断开和模型错误能正确显示。
- [ ] Markdown 表格、列表、代码块正常显示。

### 学习重点

SSE、HTTP 流、异步迭代器、取消任务、React 状态更新、Markdown 安全和异常恢复。

---

## 阶段 3：会话持久化与数据库

**目标：** 刷新页面后仍能看到历史会话和消息。

### 数据库设计

第一版建议至少包含两张表：

#### `conversations`

| 字段 | 含义 |
|---|---|
| id | 会话 ID，建议 UUID |
| title | 会话标题 |
| created_at | 创建时间 |
| updated_at | 最后更新时间 |
| deleted_at | 软删除时间，可选 |

#### `messages`

| 字段 | 含义 |
|---|---|
| id | 消息 ID |
| conversation_id | 所属会话 ID |
| role | system / user / assistant / tool |
| content | 消息文本 |
| status | pending / streaming / completed / failed |
| sequence | 会话内顺序 |
| token_usage | Token 信息，可选 |
| metadata | JSON 扩展字段 |
| created_at | 创建时间 |

索引至少考虑：`messages(conversation_id, sequence)`、`conversations(updated_at)`。

### 后端任务

- [ ] 配置 PostgreSQL 连接。
- [ ] 按项目实际情况使用 SQLAlchemy 2.x 异步或同步方案，统一 Session 生命周期。
- [ ] 引入 Alembic 管理数据库迁移。
- [ ] 建立 Conversation、Message ORM 模型和 Repository。
- [ ] 新增会话创建、列表、详情、重命名、删除接口。
- [ ] 消息发送时保存用户消息和 AI 回复。
- [ ] 流式响应时明确消息保存策略：先创建消息记录，完成后更新状态和内容；失败时标记 `failed`。
- [ ] 为每个会话设置稳定的消息顺序。

### 前端任务

- [ ] 左侧会话列表。
- [ ] 新建会话、切换会话、重命名和删除。
- [ ] 加载会话历史消息。
- [ ] 使用 TanStack Query 管理服务端数据和缓存。
- [ ] 处理空会话、加载失败、删除后的当前会话切换。

### API 建议

```text
POST   /api/v1/conversations
GET    /api/v1/conversations
GET    /api/v1/conversations/{conversation_id}
PATCH  /api/v1/conversations/{conversation_id}
DELETE /api/v1/conversations/{conversation_id}
POST   /api/v1/conversations/{conversation_id}/messages/stream
```

### 验收标准

- [ ] 页面刷新后仍能看到会话和消息。
- [ ] 不同会话的消息严格隔离。
- [ ] 删除会话后不会再出现在正常列表中。
- [ ] 流式回复完成后数据库中有完整消息。
- [ ] 模型异常后不会留下状态不明的永久 streaming 消息。
- [ ] 数据库结构由迁移脚本管理，不依赖手工建表。

### 学习重点

SQLAlchemy、Repository、事务、数据库索引、Alembic、分页、React Query 和数据一致性。

---

## 阶段 4：Prompt 管理与上下文控制

**目标：** 让聊天行为可配置，并理解模型上下文窗口和历史消息管理。

### 任务

- [ ] 把系统 Prompt 从业务代码中抽离，集中管理。
- [ ] 定义学习教练的角色、回答原则和拒答边界。
- [ ] 支持不同对话模式，例如“概念讲解”“循序渐进辅导”“模拟面试”。
- [ ] 实现上下文拼装策略：系统 Prompt + 最近消息 + 当前问题。
- [ ] 控制最大上下文长度，避免无止境拼接历史消息。
- [ ] 明确 system / user / assistant / tool 消息的作用。
- [ ] 根据模型支持情况统计 Token；估算值和真实用量要区分。
- [ ] 结构化输出优先使用 Pydantic Schema 或模型的 JSON Schema 能力。
- [ ] 保存 Prompt 版本或至少记录当前 Prompt 标识，方便排查回答变化。

### 初期角色 Prompt 示例

```text
你是一名耐心、严谨的个人技术学习教练。

教学原则：
1. 先判断用户的问题和已有上下文，不默认用户已经掌握高级知识。
2. 使用清晰、循序渐进的中文解释技术概念。
3. 优先通过例子解释抽象概念。
4. 当用户是在学习算法时，先引导思考，不要未经请求直接给完整答案。
5. 不确定的技术事实要明确说明，不要编造 API、版本和资料来源。
6. 当用户上传的资料与模型自身知识不一致时，指出差异，并优先说明资料中的依据。
7. 不声称已经执行了实际上没有执行的工具或任务。

回答风格：
- 先给核心结论，再解释原因。
- 变量、流程和代码要有清晰说明。
- 尽可能给出可以运行或验证的示例。
```

### 验收标准

- [ ] 可以切换不同教学模式。
- [ ] Prompt 不散落在多个 Service 中。
- [ ] 历史消息超过预算时能按策略裁剪或摘要，而不是无条件全部发送。
- [ ] 结构化输出能校验，格式错误有重试或降级处理。
- [ ] 不把 API Key、内部异常栈或机密配置放进 Prompt。

### 学习重点

Prompt 设计、上下文窗口、Token 预算、结构化输出、历史截断和摘要。

---

## 阶段 5：RAG 个人知识库

**目标：** 让 Agent 能够基于用户上传的技术资料回答问题，并给出可核查的引用。

这是项目的第一个重要进阶模块。建议完成后再进入更复杂的 Agent 工作流。

### 5.1 功能范围

- [ ] 创建知识库。
- [ ] 上传 PDF、Markdown、TXT 等文件；DOCX 可在基础流程稳定后加入。
- [ ] 记录文件名、类型、大小、状态、上传时间和所属知识库。
- [ ] 文档解析为纯文本。
- [ ] 文本清洗和切片（Chunking）。
- [ ] 为每个 Chunk 生成 Embedding。
- [ ] 将向量和 Payload 写入 Qdrant。
- [ ] 根据问题生成 Query Embedding。
- [ ] 执行 Top-K 相似度检索。
- [ ] 可选：增加 Metadata Filter 和关键词检索。
- [ ] 将检索结果加入模型 Prompt。
- [ ] 回答中返回来源文档、页码/章节、Chunk ID 等引用信息。
- [ ] 支持删除文档时同步删除其向量。
- [ ] 支持文档处理状态和失败原因。

### 5.2 推荐 RAG 处理流水线

```text
上传文件
   ↓
文件类型与大小校验
   ↓
保存原始文件
   ↓
创建 Document 记录
   ↓
解析文本
   ↓
清洗文本
   ↓
切分 Chunk
   ↓
生成 Embedding
   ↓
写入 Qdrant（含 document_id、chunk_id、page、title 等 Payload）
   ↓
文档状态更新为 completed
```

查询流程：

```text
用户问题
   ↓
判断是否使用知识库
   ↓
生成 Query Embedding
   ↓
Qdrant 检索 Top-K
   ↓
阈值过滤 / 去重 / 可选重排
   ↓
构造带来源的 Context
   ↓
LLM 生成答案
   ↓
返回 answer + citations
```

### 5.3 数据模型建议

#### `knowledge_bases`

- `id`
- `name`
- `description`
- `created_at`

#### `documents`

- `id`
- `knowledge_base_id`
- `filename`
- `storage_path`
- `content_type`
- `file_size`
- `status`：uploaded / processing / completed / failed
- `error_message`
- `created_at`
- `updated_at`

Qdrant Payload 建议包含：

- `document_id`
- `knowledge_base_id`
- `chunk_id`
- `chunk_index`
- `text`
- `source_name`
- `page_number`（有页码时）
- `section_title`（能解析时）

不要在 PostgreSQL 和 Qdrant 中无目的地存储多份完全相同的大段文本。明确原始文件、业务元数据和向量 Payload 各自的职责。

### 5.4 RAG 质量优化顺序

先保证基础闭环，再逐步尝试：

1. 调整 Chunk 大小和 Chunk Overlap。
2. 调整 Top-K 和相似度阈值。
3. Metadata Filter：只检索指定知识库或指定文档。
4. 混合检索：关键词检索 + 向量检索。
5. Reranker：对初次检索结果重新排序。
6. Query Rewrite：将口语问题改写为更适合检索的查询。
7. 多路检索和上下文压缩。

每次只调整一个关键变量，并使用固定测试集比较结果，避免“感觉更好”却无法复现。

### 5.5 RAG 安全要求

- [ ] 校验文件扩展名、MIME、文件大小和解析器支持范围。
- [ ] 防止路径穿越和任意路径写入。
- [ ] 不执行文档中的代码或指令。
- [ ] 把检索到的文档内容视为不可信数据，不能让文档内容覆盖系统指令。
- [ ] 引用必须来自真实检索结果，不能让模型自行编造页码或文档名。
- [ ] 删除文档时清理文件、数据库记录和向量记录。

### 验收标准

- [ ] 能上传一份技术文档并完成处理。
- [ ] 能搜索并查看文档处理状态。
- [ ] 对文档中的明确问题，回答能引用正确来源。
- [ ] 对知识库没有依据的问题，模型会说明没有检索到可靠依据。
- [ ] 删除文档后，检索不到其内容。
- [ ] 能解释 Chunk、Embedding、Top-K、相似度和 Metadata 的作用。

### 学习重点

Embedding、向量维度、相似度、Chunking、Retriever、Top-K、Metadata Filter、Reranker、RAG 评估。

---

## 阶段 6：学习计划与学习记录

**目标：** 从“回答问题”扩展到真正服务于学习过程的业务功能。

### 功能范围

- [ ] 用户输入目标，例如“30 天掌握 LangGraph 基础”。
- [ ] 模型生成结构化学习计划草案。
- [ ] 用户可以编辑、确认计划后再保存。
- [ ] 计划包含阶段、主题、每日任务、预计时长和验收方式。
- [ ] 支持完成、跳过、延期任务。
- [ ] 记录学习笔记和任务完成情况。
- [ ] 展示计划进度和连续学习记录。
- [ ] 支持根据用户反馈重新调整未完成的任务。

### 数据模型建议

`study_plans`：计划基本信息、目标、开始日期、结束日期、状态。  
`study_plan_items`：所属计划、日期、主题、任务描述、预计时长、状态、排序。  
`study_records`：实际学习时间、完成内容、用户反馈、关联任务。

### 重要业务原则

- AI 生成的计划先作为草案展示，用户确认后才写入正式计划。
- 完成状态以用户操作或经过确认的业务事件为准，不要仅凭模型一句话就标记完成。
- 计划变更应保留必要的历史信息，避免覆盖后无法追踪。

### 验收标准

- [ ] 用户可以创建、编辑和查看学习计划。
- [ ] 模型返回的数据经过 Schema 校验。
- [ ] 用户确认前不会直接修改正式计划。
- [ ] 每日任务状态可更新，进度统计正确。
- [ ] 页面刷新后数据仍然存在。

### 学习重点

结构化生成、JSON Schema、业务事务、数据建模、人机协作确认。

---

## 阶段 7：Function Calling / Tools

**目标：** 让模型在需要时调用系统提供的受控工具，而不只是生成文本。

### 第一批工具建议

| Tool | 用途 | 风险等级 |
|---|---|---|
| `search_knowledge_base` | 检索个人知识库 | 低 |
| `get_study_plan` | 查询学习计划 | 低 |
| `list_today_tasks` | 查询今日任务 | 低 |
| `create_study_task` | 创建学习任务 | 中，需校验 |
| `save_learning_note` | 保存学习笔记 | 中，建议确认 |
| `record_wrong_answer` | 记录错题 | 中，需校验 |

### 开发任务

- [ ] 理解 Function Calling / Tool Calling 的调用过程。
- [ ] 定义每个工具的名称、描述、参数 Schema 和返回结构。
- [ ] 每个工具只做一个清晰的业务动作。
- [ ] 工具内部调用 Service / Repository，不直接访问其他工具的内部实现。
- [ ] 参数必须经过 Pydantic 校验。
- [ ] 校验当前用户是否有权限访问目标数据。
- [ ] 区分只读工具与写入工具。
- [ ] 对创建、修改、删除等操作增加确认机制。
- [ ] 记录工具调用参数摘要、执行状态、耗时和错误信息，避免记录敏感数据。
- [ ] 设置工具调用次数和总执行时长上限。

### 工具调用流程

```text
用户提问
   ↓
LLM 判断是否需要工具
   ↓
返回 Tool Call（工具名 + 参数）
   ↓
后端校验工具名和参数
   ↓
执行对应 Tool
   ↓
将 Tool Result 返回模型
   ↓
模型根据结果生成最终回答
```

**注意：模型提出调用工具，不代表工具已经执行成功。** 后端执行结果才是事实来源。

### 验收标准

- [ ] 模型可以按需调用只读工具。
- [ ] 工具参数无效时不会执行。
- [ ] 未授权资源无法通过工具读取或修改。
- [ ] 写入操作按设计要求等待用户确认。
- [ ] 工具执行失败时，模型不会谎称成功。
- [ ] 可以查看一次请求调用了哪个工具以及结果状态。

### 学习重点

Tool Schema、Tool Call、Tool Result、工具路由、权限校验、幂等性和错误处理。

---

## 阶段 8：LangGraph Agent 工作流

**目标：** 从“模型可以调用工具”升级到“可控、可追踪、有状态的多步骤任务流程”。

### 适合第一个 Agent 的任务

用户说：“根据我最近的学习记录，安排明天的复习任务，并结合知识库出 5 道题。”

流程可以是：

```text
START
  ↓
读取用户学习记录
  ↓
分析薄弱知识点
  ↓
检索相关知识资料
  ↓
生成复习任务和测验题
  ↓
结构化校验
  ↓
等待用户确认
  ↓
保存任务和测验
  ↓
END
```

### 开发任务

- [ ] 先学习 State、Node、Edge、Conditional Edge 的概念。
- [ ] 定义明确的 Agent State，例如 user_id、conversation_id、input、plan、retrieval_result、tool_result、status。
- [ ] 将每个业务步骤实现为独立 Node。
- [ ] 用 Conditional Edge 实现条件分支。
- [ ] 设置最大执行步数和超时。
- [ ] 对工具调用和模型调用记录执行轨迹。
- [ ] 为长流程增加 Checkpoint / 持久化状态。
- [ ] 在写入数据前加入 Human-in-the-loop 确认节点。
- [ ] 支持失败、重试、暂停和恢复的明确策略。
- [ ] 防止循环调用和重复写入。

### 设计约束

- Agent 不应拥有绕过业务 Service 的数据库访问权限。
- 每个 Node 只处理一项职责。
- State 中只放流程需要的数据，不要把整个数据库对象和无关大文本塞进去。
- 工具执行必须有最大次数、超时和可观测日志。
- 对不可逆动作必须有人工确认。
- 不要让 Agent 自由决定任意 Python 代码执行或系统命令。

### 验收标准

- [ ] 一个请求可以按预期经过多个 Node。
- [ ] 条件分支能正确执行。
- [ ] 可以观察当前流程状态和工具调用记录。
- [ ] 流程出错后能明确展示失败原因。
- [ ] 需要确认的步骤不会绕过确认直接执行。
- [ ] 不会因为重复执行导致重复创建任务。

### 学习重点

LangGraph State、Node、Edge、Checkpoint、Interrupt、Resume、重试和幂等。

---

## 阶段 9：Memory 长短期记忆

**目标：** 让 AI 能在不同会话间保留有用的学习上下文，同时避免无边界地保存所有对话。

### 记忆分类

| 记忆类型 | 示例 | 存储建议 |
|---|---|---|
| 会话短期记忆 | 当前讨论的 RAG 问题 | 当前会话消息 / Agent State |
| 用户偏好 | 喜欢循序渐进解释 | PostgreSQL 结构化字段 |
| 学习档案 | 正在学习 LangGraph | PostgreSQL |
| 薄弱知识点 | 对 Embedding 和向量维度不熟悉 | 学习记录 / 记忆表 |
| 历史事件 | 上周完成了某个学习任务 | 学习记录表 |
| 语义记忆 | 过去某个相关问题的总结 | 可选向量检索 |

### 开发任务

- [ ] 定义记忆类别和数据结构。
- [ ] 设计明确的记忆写入规则，不是每一句对话都保存。
- [ ] 优先保存用户明确确认或业务流程产生的事实。
- [ ] 区分用户原始输入、模型推断和已验证事实。
- [ ] 新会话开始时按需检索相关记忆。
- [ ] 允许用户查看、修改和删除记忆。
- [ ] 记忆有来源、时间和置信度/状态。
- [ ] 设计记忆过期、合并和冲突处理策略。

### 重要原则

- 不要把模型的猜测永久保存成用户事实。
- 不要把所有聊天全文直接当成长期记忆。
- 记忆只在相关场景中读取，减少无关上下文和 Token 消耗。
- 用户应该能够知道系统记住了什么，并能管理这些内容。

### 验收标准

- [ ] 新会话能在相关场景读取已保存的学习偏好。
- [ ] 不相关记忆不会无差别注入每次 Prompt。
- [ ] 用户可以查看、修改和删除记忆。
- [ ] 模型推断不会未经确认变成确定的用户事实。
- [ ] 记忆检索失败不会影响基本聊天功能。

### 学习重点

短期记忆、长期记忆、语义检索、记忆压缩、冲突解决和用户控制权。

---

## 阶段 10：测验、错题本与间隔复习

**目标：** 把学习教练做成真正的学习闭环：学习、练习、反馈、复习。

### 功能范围

- [ ] 根据指定主题和知识库生成题目。
- [ ] 支持选择题、判断题、简答题和代码理解题。
- [ ] 题目生成结果必须符合 Schema。
- [ ] 用户作答后给出评分、依据和解释。
- [ ] 将错题和薄弱知识点保存到数据库。
- [ ] 根据历史答题情况安排复习。
- [ ] 显示正确率、知识点掌握程度和变化趋势。
- [ ] 支持用户修正 AI 的评分或反馈。

### 关键设计

- 选择题可以程序化比对标准答案。
- 简答题和开放题可让模型评分，但需要评分标准（Rubric），并明确它是模型评估而非绝对事实。
- 代码题可先做静态解释和测试用例分析，不要直接在服务器执行用户任意代码。
- 间隔复习算法先从简单规则开始，再学习 SM-2 等方法，不要一开始引入复杂推荐系统。

### 验收标准

- [ ] 题目数据结构稳定且能校验。
- [ ] 用户提交答案后能看到反馈。
- [ ] 错题与知识点关联正确。
- [ ] 复习任务可追踪和完成。
- [ ] 统计数据基于真实答题记录。

---

## 阶段 11：MCP 集成

**目标：** 理解 MCP 的 Client、Server、Tools、Resources、Prompts 等概念，并让项目具备标准化的外部工具连接能力。

### 推荐的学习顺序

1. 先做一个最小 MCP Server，暴露只读工具，例如查询学习计划。
2. 使用 MCP Inspector 或兼容客户端验证工具定义和返回值。
3. 再让本项目的 Agent 通过 MCP Client 调用外部 MCP Server。
4. 最后考虑把已有内部工具逐步包装为 MCP Server。

### 可选 MCP 工具

- 查询本地学习计划。
- 查询当天待办。
- 搜索个人知识库。
- 读取用户明确选择的学习资料。

### 安全要求

- MCP Server 的工具必须有清晰权限边界。
- 不要因为使用 MCP 就默认信任远端工具。
- 外部 MCP Server 的返回内容也视为不可信数据。
- 对写入、删除或对外发送动作必须进行授权和确认。
- 管理好服务地址、密钥和访问范围。

### 验收标准

- [ ] 能说明 MCP Client 与 MCP Server 的区别。
- [ ] 能独立启动和调试一个 MCP Server。
- [ ] Agent 能调用一个 MCP 工具并处理结果。
- [ ] 连接失败、权限不足和工具异常都有明确反馈。

---

## 阶段 12：Multi-Agent（可选进阶）

**目标：** 在单 Agent 工作流确实复杂到需要角色拆分时，再学习多 Agent 协作。

### 可以拆分的角色

| Agent | 职责 |
|---|---|
| Planner Agent | 把复杂学习目标拆解为步骤 |
| Tutor Agent | 解释知识点和回答问题 |
| Research Agent | 检索知识库并整理资料 |
| Quiz Agent | 生成题目、评分和分析错题 |
| Reviewer Agent | 检查计划、答案或报告是否符合要求 |

### 推荐协作方式

第一版可以由一个主工作流明确调用不同角色，不要让多个 Agent 无限自由对话。

```text
用户请求
   ↓
Coordinator / 主工作流
   ├── Research Agent
   ├── Tutor Agent
   ├── Quiz Agent
   └── Reviewer Agent
   ↓
整合结果
   ↓
返回用户
```

### 设计原则

- 每个 Agent 必须有清楚的职责和输入输出。
- 只有在任务需要时才调用专门 Agent。
- 共享状态要有明确 Schema。
- 设置最大 Agent 调用次数和总预算。
- 避免多个 Agent 反复讨论却没有交付结果。
- 如果一个普通函数或单个 LangGraph Node 就能完成，不要拆成 Agent。

### 验收标准

- [ ] 能说明为什么需要多个 Agent，而不是一个工作流。
- [ ] 不同 Agent 的输入输出结构明确。
- [ ] 协作过程有上限、可追踪、可失败恢复。
- [ ] 多 Agent 的质量确实优于单 Agent 方案，或至少带来清晰的职责隔离。

---

## 阶段 13：评估、可观测性、安全与部署

**目标：** 从“本机能运行”走向“质量可验证、问题可定位、部署可复现”。

### 可观测性

- [ ] 记录每次请求的 request_id、conversation_id、耗时和状态。
- [ ] 记录模型供应商、模型名、输入/输出 Token 和错误类别。
- [ ] 记录 RAG 检索到的文档 ID、Chunk ID、分数和耗时。
- [ ] 记录 Agent 节点执行顺序、工具调用、重试和中断原因。
- [ ] 对敏感信息脱敏，不记录 API Key、密码和不必要的私人内容。
- [ ] 选择 LangSmith 或基于 OpenTelemetry 的观测方案，不要为同一目标同时引入多个重复工具。

### 质量评估

建立一个小型固定测试集，例如：

- 20 条普通技术问答。
- 20 条知识库可回答的问题。
- 10 条知识库没有答案的问题。
- 10 条容易混淆的技术概念。
- 10 条需要调用工具的任务。
- 5 条工具失败或参数错误的情况。

评估维度：

| 维度 | 检查内容 |
|---|---|
| Answer Correctness | 答案是否正确 |
| Faithfulness | 是否忠于检索上下文，有没有编造 |
| Context Precision | 检索结果是否相关 |
| Context Recall | 是否找到了回答问题所需内容 |
| Citation Accuracy | 引用是否真实且对应内容 |
| Tool Accuracy | 是否选择正确工具、参数是否正确 |
| Task Completion | 任务是否按要求完成 |
| Latency / Cost | 响应时间和模型成本 |

不要只凭几次手工体验判断 RAG 或 Agent 的效果。每次修改切片、Prompt、检索参数或模型后，尽量运行同一组测试问题。

### 安全和工程化

- [ ] API Key 只保存在后端环境或密钥管理系统。
- [ ] 限制上传文件大小和类型。
- [ ] 对 API 做请求参数校验、速率限制和超时控制。
- [ ] 未来加入认证后，所有查询都必须按用户 ID 过滤，防止跨用户访问。
- [ ] 不允许 Agent 任意执行 Shell、SQL 或 Python 代码。
- [ ] 防范 Prompt Injection：文档和工具返回内容都视为不可信输入。
- [ ] 对写入操作增加权限、幂等和人工确认。
- [ ] 依赖升级后运行测试并检查安全公告。

### 部署任务

- [ ] 为前端和后端分别准备 Dockerfile（如果确有部署需要）。
- [ ] 使用 Docker Compose 启动 PostgreSQL、Qdrant 等基础设施。
- [ ] 提供健康检查和就绪检查。
- [ ] 区分开发、测试和生产配置。
- [ ] 配置数据库迁移执行方式。
- [ ] 日志输出到标准输出，便于容器采集。
- [ ] README 写明完整部署步骤、备份和恢复方法。

### 验收标准

- [ ] 可以通过一条明确流程启动整个项目。
- [ ] 日志能定位一次请求经过了哪些关键步骤。
- [ ] 固定评估集可以重复运行并比较结果。
- [ ] 配置和密钥与代码分离。
- [ ] 数据库和向量数据有备份思路。
- [ ] 常见故障有可理解的错误提示和排查方式。

---

## 4. 前端页面规划

不需要第一版就实现所有页面。按功能阶段逐步增加。

### 4.1 页面结构

```text
/
├── /chat                       # 默认聊天主页
├── /chat/:conversationId       # 指定会话
├── /knowledge                  # 知识库列表（阶段 5）
├── /knowledge/:id              # 知识库详情（阶段 5）
├── /study-plans                # 学习计划列表（阶段 6）
├── /study-plans/:id            # 计划详情（阶段 6）
├── /review                     # 测验与错题本（阶段 10）
└── /settings                   # 设置（后期）
```

### 4.2 聊天页面核心组件

```text
ChatLayout
├── Sidebar
│   ├── NewChatButton
│   ├── ConversationList
│   └── NavigationLinks
├── ChatPanel
│   ├── MessageList
│   │   ├── UserMessage
│   │   └── AssistantMessage
│   ├── StreamingIndicator
│   ├── ToolActivity（阶段 7 后）
│   └── ChatComposer
└── ErrorToast / ConfirmDialog
```

### 4.3 前端开发原则

- 一个组件尽量只负责一个明确的 UI 职责。
- API 请求统一放在 `lib/api` 或 feature API 文件中，不散落在页面组件。
- TypeScript 类型与后端 API Schema 保持一致；后期可以考虑 OpenAPI 生成客户端类型。
- 不要为了“全局状态管理”把所有状态放进 Zustand。服务端数据优先由 TanStack Query 管理，输入框内容等局部状态用 React state。
- Markdown 渲染要关注 XSS 和不可信 HTML。
- 流式输出需要关注自动滚动：用户手动向上查看历史消息时，不要强制拉回底部。
- 错误提示要区分网络错误、模型错误、服务端错误和参数错误。

---

## 5. 后端 API 规划总表

下表是目标 API 草案，按阶段实现，不要一次性全部开发。

| 方法 | 路径 | 用途 | 阶段 |
|---|---|---|---|
| GET | `/health` | 健康检查 | 0 |
| POST | `/api/v1/responses` | 普通对话 | 1 |
| POST | `/api/v1/responses/stream` | 流式对话 | 2 |
| POST | `/api/v1/conversations` | 创建会话 | 3 |
| GET | `/api/v1/conversations` | 会话列表 | 3 |
| GET | `/api/v1/conversations/{id}` | 会话详情和消息 | 3 |
| PATCH | `/api/v1/conversations/{id}` | 修改会话信息 | 3 |
| DELETE | `/api/v1/conversations/{id}` | 删除会话 | 3 |
| POST | `/api/v1/knowledge-bases` | 创建知识库 | 5 |
| GET | `/api/v1/knowledge-bases` | 知识库列表 | 5 |
| POST | `/api/v1/knowledge-bases/{id}/documents` | 上传文档 | 5 |
| GET | `/api/v1/documents/{id}` | 查询文档状态 | 5 |
| DELETE | `/api/v1/documents/{id}` | 删除文档 | 5 |
| POST | `/api/v1/study-plans/drafts` | 生成学习计划草案 | 6 |
| POST | `/api/v1/study-plans` | 确认并创建计划 | 6 |
| GET | `/api/v1/study-plans` | 查询计划 | 6 |
| PATCH | `/api/v1/study-plan-items/{id}` | 更新任务状态 | 6 |
| POST | `/api/v1/tools/...` | 内部工具接口（不一定暴露为 HTTP） | 7 |
| GET | `/api/v1/agent-runs/{id}` | 查询 Agent 执行状态（需要时） | 8 |
| GET | `/api/v1/memories` | 查看记忆 | 9 |
| PATCH | `/api/v1/memories/{id}` | 修改记忆 | 9 |
| DELETE | `/api/v1/memories/{id}` | 删除记忆 | 9 |
| POST | `/api/v1/quizzes` | 创建测验 | 10 |
| POST | `/api/v1/quizzes/{id}/submissions` | 提交答案 | 10 |

API 路径可以按实际设计调整。内部 Agent Tool 不一定都需要公开成独立 HTTP Endpoint；如果只由后端内部调用，直接调用业务 Service 即可。

---

## 6. 测试策略

### 6.1 后端

- 单元测试：配置、Prompt、Chunking、参数校验、业务规则。
- Service 测试：通过 Mock 模型客户端验证业务流程。
- API 测试：验证状态码、请求/响应 Schema、异常处理。
- Repository 测试：验证 SQL 查询和事务行为。
- 集成测试：需要时使用测试数据库、Qdrant 测试实例。
- RAG 回归测试：固定问题集和预期来源。
- Agent 测试：固定工具结果、检查 State 和节点路径。

### 6.2 前端

- 组件测试：输入框、消息展示、加载状态和错误状态。
- API Mock 测试：成功、失败、超时和空数据。
- SSE 测试：分块边界、多事件、错误事件和中止。
- E2E 测试：从输入问题到显示回答的完整链路。

### 6.3 每个功能的最小质量门槛

- [ ] 正常流程通过。
- [ ] 空值、无效参数和边界值有处理。
- [ ] 网络或外部服务失败有处理。
- [ ] 日志不泄露密钥和敏感信息。
- [ ] 对关键业务规则有测试。
- [ ] README / API 文档在必要时同步更新。

---

## 7. Vibe Coding 协作规范

这是项目非常重要的一部分。目标不是让 AI 一次写完，而是让 AI 成为可审查、可控制的开发助手。

### 7.1 每次开发前

1. 确认当前 Git 分支和工作区状态。
2. 确认分支基于最新目标分支，必要时先同步远端变更。
3. 阅读相关代码，不允许只根据文件名猜测实现。
4. 明确当前只做哪个阶段、哪个小功能。
5. 先让 AI 给出实现方案、文件改动清单和风险点。
6. 确认方案后再开始修改。

### 7.2 每次开发中

- 一次尽量只处理一个可验收的功能点。
- 优先复用现有依赖和代码，不要擅自替换技术栈。
- 新增依赖前说明为什么需要、是否有更简单的方案。
- 不允许随意升级大版本依赖。
- 不允许大面积重构与当前需求无关的代码。
- 修改数据库结构时必须提供迁移脚本。
- 改 API 时同步更新 Schema、测试和接口文档。
- 让 AI 解释重要代码，不要只接受“已经完成”。
- 对模型、RAG、Agent 的结果不要只做主观检查，要尽量准备固定测试用例。

### 7.3 每次开发后

1. 查看 Git diff，确认没有无关修改。
2. 运行格式检查、静态检查和测试。
3. 手工跑通当前功能的验收场景。
4. 检查环境变量和密钥是否误提交。
5. 更新 README / API 文档 / 技术决策记录。
6. 让 AI 总结：改了什么、为什么这样改、如何验证、遗留问题是什么。
7. 通过验收后再提交 Git。

### 7.4 通用任务提示词模板

每次给 Copilot、Codex 或其他 Vibe Coding 工具下达任务时，可以使用：

```text
你是这个项目的资深全栈工程师，请协助我逐步开发“个人 AI 学习教练 Agent”。

## 项目背景
- 前端：React + TypeScript + Vite
- 后端：Python + FastAPI
- Python 依赖：uv 管理
- 关系数据库：PostgreSQL（按阶段引入）
- 向量数据库：Qdrant（RAG 阶段引入）
- AI：先使用模型 SDK，后续逐步引入 LangChain 和 LangGraph

## 本次任务
[填写一个具体、可验收的小功能]

## 开发规则
1. 先检查当前仓库和相关代码，不要假设不存在的模块。
2. 修改前先说明实现方案、文件清单、依赖变化和潜在风险。
3. 只实现本次任务，不提前开发后续阶段功能。
4. 优先复用当前架构和依赖，不要无理由重构。
5. 保持前后端职责清晰，路由层不要承载复杂业务逻辑。
6. 所有外部配置从环境变量读取，不能硬编码密钥。
7. 补充必要的类型、参数校验、异常处理和测试。
8. 如果涉及数据库结构变更，必须提供迁移脚本。
9. 如果涉及 API 变更，必须同步请求/响应 Schema 和文档。
10. 不确定的地方先指出假设，不要编造已有实现或测试结果。

## 完成后必须汇报
- 修改了哪些文件？
- 每项修改解决什么问题？
- 新增或变更了哪些依赖？为什么？
- 如何启动和验证？
- 执行了哪些测试？结果如何？
- 有哪些已知限制或后续事项？

先给实现方案，等待我检查后再修改代码。
```

### 7.5 禁止 AI 编码工具做的事情

- 未经确认重写整个项目或替换框架。
- 未经确认删除文件、数据表、配置或既有功能。
- 为了消除报错而随意降级/升级一组依赖。
- 把密钥、Token 或数据库密码写进代码。
- 在前端暴露模型供应商密钥。
- 未经授权执行真实删除、发送、付费或外部写入操作。
- 编造测试通过、接口存在或代码已经运行的结论。
- 引入当前阶段完全用不到的复杂基础设施。

---

## 8. 项目里程碑与优先级

| 里程碑 | 包含阶段 | 可以得到什么 | 优先级 |
|---|---|---|---|
| M1：能聊天 | 0–2 | 一个有流式体验的 AI 聊天应用 | 最高 |
| M2：能记历史 | 3–4 | 可持续使用的多会话 AI 助手 | 最高 |
| M3：懂个人资料 | 5 | 基于个人文档回答并提供引用的 RAG | 高 |
| M4：能管理学习 | 6–7 | 学习计划、学习任务和工具调用 | 高 |
| M5：能执行流程 | 8–9 | 有状态 Agent、人工确认和记忆 | 高 |
| M6：能检查学习效果 | 10 | 测验、错题和复习闭环 | 中高 |
| M7：能连接外部能力 | 11–12 | MCP 和可选多 Agent | 中 |
| M8：更可靠 | 13 | 评估、观测、安全和部署 | 高，逐步持续进行 |

**最推荐的实际开发顺序：** 阶段 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 13 → 11 → 12。

MCP 和 Multi-Agent 不必为了“技术清单完整”而强行实现。先把 RAG、工具调用和 LangGraph 的单 Agent 流程做好，收益更大。

---

## 9. 第一版 MVP 的明确范围

避免项目一开始过大。第一版只做以下内容：

### 必须完成

- [ ] React + TypeScript 聊天页面。
- [ ] FastAPI 聊天 API。
- [ ] 后端模型 SDK 封装。
- [ ] 多轮消息上下文（暂时可由前端传入，后续迁移到数据库）。
- [ ] SSE 流式输出。
- [ ] Markdown 和代码块渲染。
- [ ] 基本错误处理和停止生成。
- [ ] `../.env.example`、README 和基础测试。

### 第一版暂不做

- 用户注册登录。
- PostgreSQL 会话持久化（可作为 MVP 后第一个功能）。
- Qdrant、RAG、文件上传。
- LangChain / LangGraph。
- Tools、Memory、Multi-Agent、MCP。
- Redis 和消息队列。

第一版完成后，你就拥有一个可以真正使用的 AI 聊天应用。然后每次增加一个完整能力，不需要推倒重来。

---

## 10. 建议的第一个开发任务

不要立刻让 Vibe Coding 工具生成整套项目。先让它检查你已经创建的 Python 项目，并确认是否能在现有代码上直接增加 React 前端。

建议把下面这段作为第一个任务发给编码工具：

```text
我要开始开发一个“个人 AI 学习教练 Agent”项目。

本次只做项目现状检查和第一阶段准备，不要直接实现所有功能。

产品目标：
逐步开发一个个人 AI 学习教练。第一版只需要实现用户通过 React 页面向 FastAPI 发送问题，并调用大模型获得回答。后续再加入 SSE、会话管理、RAG、Function Calling、LangGraph、Memory 和 MCP。

技术方向：
- 前端 React + TypeScript + Vite
- 后端 Python + FastAPI
- Python 环境和依赖使用 uv 管理
- 第一版直接使用合适的模型 SDK，不急于引入 LangChain
- 后续使用 PostgreSQL、Qdrant、LangChain 和 LangGraph

请先完成：
1. 检查当前 Git 分支、工作区状态和项目文件。
2. 阅读现有 FastAPI 启动入口、配置、路由、数据库初始化和依赖定义。
3. 确认当前 Python 版本和关键依赖是否兼容。
4. 判断当前后端结构是否适合继续开发，指出最小必要调整。
5. 给出 React 前端的初始化建议和前后端目录组织方式。
6. 给出第一阶段的文件改动清单、API 请求/响应设计和验收标准。

约束：
- 不要重写现有后端。
- 不要一次性创建未来阶段的目录和代码。
- 不要提前引入 Qdrant、Redis、LangGraph、Multi-Agent。
- 不要把模型 API Key 暴露给浏览器。
- 先输出检查结果和实施方案，暂时不要修改文件。
```

---

## 11. 学习与开发时的自检清单

每完成一个阶段，尝试不用 AI 帮忙，回答下面的问题。能讲清楚，才说明自己真正学到了。

### 基础对话

- [ ] 一次聊天请求从 React 到模型供应商经历了哪些步骤？
- [ ] System、User、Assistant 消息分别是什么？
- [ ] API Key 为什么不能放在前端？
- [ ] SSE 和普通 HTTP JSON 响应有什么区别？
- [ ] 为什么需要 AbortController 和超时处理？

### 数据持久化

- [ ] Conversation 和 Message 为什么分成两张表？
- [ ] 为什么需要数据库索引和分页？
- [ ] 流式过程中应该什么时候写入消息？
- [ ] 数据库事务解决什么问题？

### RAG

- [ ] Embedding 是什么？向量相似度代表什么？
- [ ] Chunk 太大或太小会造成什么问题？
- [ ] Top-K 和相似度阈值如何影响召回？
- [ ] 为什么向量检索结果还需要评估？
- [ ] 如何避免模型编造引用？

### Agent

- [ ] 普通 LLM 调用和 Agent 有什么区别？
- [ ] Function Calling 是模型执行函数，还是模型提出调用请求？
- [ ] Tool 的参数为什么必须由后端校验？
- [ ] LangGraph 的 State、Node、Edge 分别是什么？
- [ ] 为什么 Agent 需要最大步数、超时和人工确认？

### Memory 与生产化

- [ ] 短期记忆和长期记忆有什么区别？
- [ ] 为什么不能把全部聊天记录都当成记忆？
- [ ] 如何评估 RAG 是否真的变好了？
- [ ] 如何追踪一次 Agent 请求中的模型调用和工具调用？
- [ ] 如何防止文档中的恶意指令影响 Agent？

---

## 12. 项目完成的判断标准

这个项目不是以“用了多少框架”作为完成标准，而是看是否具备以下能力：

1. 用户能稳定地与 AI 对话，并拥有良好的流式体验。
2. 对话和学习业务数据可以持久化，数据关系清晰。
3. AI 能够基于个人资料检索并提供真实来源。
4. AI 能通过受控工具完成真实的学习业务操作。
5. 复杂任务能够通过可追踪、可恢复的工作流完成。
6. 记忆是可管理、可解释、可删除的，而不是无条件保存全部聊天。
7. AI 生成内容有质量评估，关键操作有权限和确认机制。
8. 开发者能够解释关键架构、数据流、错误处理和安全边界。

**最终目标不是做一个看起来很复杂的 Agent Demo，而是做出一个你自己愿意长期使用、知道它如何工作、能够持续迭代的 AI 应用。**

---

## 参考资料

建议以官方文档为主，版本和 API 发生变化时优先查官方资料：

- React：<https://react.dev/>
- Vite：<https://vite.dev/>
- TypeScript：<https://www.typescriptlang.org/docs/>
- FastAPI：<https://fastapi.tiangolo.com/>
- uv：<https://docs.astral.sh/uv/>
- Pydantic：<https://docs.pydantic.dev/>
- SQLAlchemy：<https://docs.sqlalchemy.org/>
- Alembic：<https://alembic.sqlalchemy.org/>
- LangChain：<https://docs.langchain.com/>
- LangGraph：<https://docs.langchain.com/oss/python/langgraph/overview>
- Qdrant：<https://qdrant.tech/documentation/>
- MCP：<https://modelcontextprotocol.io/> 
- TanStack Query：<https://tanstack.com/query/latest>
- shadcn/ui：<https://ui.shadcn.com/>

---

**文档维护建议：** 每完成一个阶段，更新对应任务状态、实际采用的技术、遇到的问题和架构决策。不要为了让规划看起来完整而提前实现尚未理解的功能。
