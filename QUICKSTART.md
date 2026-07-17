# 快速启动指南

## 1. 准备环境

- Python 3.11+
- Node.js 20+（仅默认 stdio MCP server 需要）

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## 2. 配置模型

```bash
cp .env.example .env
```

DashScope 示例：

```bash
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_API_KEY=your-api-key
SUPERVISOR_MODEL=qwen-plus
RESEARCHER_MODEL=qwen-plus
WRITER_MODEL=qwen-plus
CODER_MODEL=qwen-coder-plus
```

OpenAI 示例：

```bash
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-api-key
SUPERVISOR_MODEL=gpt-4o-mini
```

`MODEL_PROVIDER` 当前主要用于配置描述；实际请求由 `OPENAI_BASE_URL`、`OPENAI_API_KEY` 和各 Agent 模型 ID 决定。

## 3. 启动

```bash
python main.py
```

访问 `http://localhost:8000`，健康检查为：

```bash
curl http://localhost:8000/health
```

## 4. 配置 API Key 边界

本地单人开发可不设置。只要服务可能被其他人访问，就应在 `.env` 中设置：

```bash
SWARM_API_KEY=replace-with-a-long-random-value
```

API 客户端使用下面任一种方式：

```bash
X-API-Key: replace-with-a-long-random-value
Authorization: Bearer replace-with-a-long-random-value
```

Web UI 右上角可以配置 API Key，值只保存在 `sessionStorage`。

## 5. 调用聊天接口

```bash
curl -N http://localhost:8000/v1/agents/default/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H "X-API-Key: $SWARM_API_KEY" \
  -d '{"message":"先调研多 Agent 的主要风险，再写一份决策摘要"}'
```

响应头 `X-Session-Id` 返回新建的 UUID。后续请求可将它作为 `session_id` 传入。

## 6. 验证协作与安全契约

```bash
pip install -r requirements-dev.txt
python tests/test_all.py
python -m pytest tests/test_mvp_contracts.py -q
```

契约测试不消耗真实模型 token，它用确定性模型替身验证：

- `researcher → writer → supervisor` 的完整委派；
- 黑板成果注入；
- 同一回合多个 `spawn_agent` 的真实并发时序；
- MCP 初始化、工具发现和调用；
- 审批超时拒绝、API Key 和 UUID 会话边界。

## 7. Docker

```bash
docker compose up --build
```

对外开放前至少确认：

- `SWARM_API_KEY` 已设置；
- 由 Nginx/Caddy 等提供 HTTPS；
- `sessions` 与 workspace 卷的权限符合预期；
- 不把 `.env`、API Key 或会话数据提交到 Git。

## 当前限制

- 会话后端只有本地文件，Redis/SQLite 尚未实现。
- 并行任务不是持久化队列，进程退出后不能恢复。
- 默认没有 shell 执行工具，也没有完整操作系统沙箱。
- 第三方 MCP server 首次启动可能由 `npx -y` 下载依赖，需要网络。
