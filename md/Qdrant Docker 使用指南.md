# Qdrant Docker 本地使用指南

## 1. 当前用途

本项目使用 Qdrant 学习向量数据库和 RAG 基础概念。目前只准备本地运行环境，
还没有把 Qdrant Client 接入 FastAPI，也不会执行向量化、建表或业务数据写入。

Qdrant 和 PostgreSQL 职责不同：

- PostgreSQL 保存用户、会话、消息和学习记录等业务数据。
- Qdrant 保存文档向量及用于过滤和展示来源的 Payload。
- 原始文件仍由文件存储或业务数据库管理，不应无目的地重复保存。

## 2. 启动前提

需要安装并启动 Docker Desktop。确认本机可用：

```bash
docker --version
docker compose version
docker info
```

项目根目录的 `docker-compose.yml` 只包含 Qdrant，不需要启动 PostgreSQL。

## 3. 启动与验证

在后端仓库根目录执行：

```bash
cd /Users/yancenxin/PycharmProjects/yan-ai-agent-python
docker compose up -d qdrant
docker compose ps
curl --fail http://127.0.0.1:6333/readyz
```

`readyz` 成功时返回 Qdrant 已准备好服务的状态。也可以查看完整状态：

```bash
curl --fail http://127.0.0.1:6333/
```

浏览器访问 Dashboard：

```text
http://127.0.0.1:6333/dashboard
```

## 4. 连接地址

当前本地环境使用：

| 用途 | 地址 |
| --- | --- |
| REST API | `http://127.0.0.1:6333` |
| Web Dashboard | `http://127.0.0.1:6333/dashboard` |
| gRPC | `127.0.0.1:6334` |

`.env.example` 对应变量：

```dotenv
QDRANT_URL=http://127.0.0.1:6333
QDRANT_GRPC_URL=http://127.0.0.1:6334
QDRANT_HTTP_PORT=6333
QDRANT_GRPC_PORT=6334
QDRANT_API_KEY=
QDRANT_COLLECTION=learning_documents
```

本地学习实例只绑定到 `127.0.0.1`，不会公开到局域网。部署到共享或公网环境时，
应启用认证、TLS 和访问控制，不能继续使用当前无 API Key 配置。

## 5. 数据持久化

Compose 创建 named volume 持久化数据。默认项目名由仓库目录决定，数据保存在
Docker 管理的卷中，而不是仓库目录。停止或删除容器通常不会丢失集合：

```bash
docker compose stop qdrant
docker compose down
```

再次启动时仍会读取已有数据：

```bash
docker compose up -d qdrant
```

只有下面的命令会同时删除 Qdrant volume，清空所有本地学习数据：

```bash
docker compose down -v
```

执行 `down -v` 前要确认不需要保留数据。仓库中不应提交 Qdrant 数据文件。

## 6. 日志与维护

查看容器状态和日志：

```bash
docker compose ps
docker compose logs --tail=100 qdrant
```

更新镜像并重启：

```bash
docker compose pull qdrant
docker compose up -d qdrant
```

当前学习环境固定使用已验证的官方 `qdrant/qdrant:v1.20.3` 镜像，避免 `latest`
在后续拉取时发生版本漂移。升级版本前需要重新验证 API 和现有数据兼容性。

## 7. 最小 API 验证

列出现有集合：

```bash
curl --fail \
  http://127.0.0.1:6333/collections
```

响应中 `status` 为 `ok` 且可以返回空集合列表，说明 REST API 可用。
后续 RAG 阶段再通过 Python 客户端创建集合、写入向量和执行 Top-K 检索，
避免在环境准备阶段提前引入应用依赖和业务代码。

## 8. 常见问题

### 端口被占用

如果 `6333` 或 `6334` 已被使用，可以复制 `.env.example` 为 `.env`，并在 `.env`
中覆盖宿主机端口：

```dotenv
QDRANT_HTTP_PORT=16333
QDRANT_GRPC_PORT=16334
QDRANT_URL=http://127.0.0.1:16333
QDRANT_GRPC_URL=http://127.0.0.1:16334
```

Qdrant 容器内部仍使用 `6333` 和 `6334`。

### 容器启动后 `readyz` 无响应

先检查容器和日志：

```bash
docker compose ps
docker compose logs --tail=200 qdrant
```

重点确认 Docker Desktop 已启动、端口未冲突、镜像拉取完整，以及容器未进入
重启循环。不要立即清理 volume，防止已有学习数据丢失。
