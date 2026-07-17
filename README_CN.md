# SwarmAgent — 可运行的多 Agent 协作模板

[English](README.md) | **中文**

[![GitHub](https://img.shields.io/badge/GitHub-hanmengkai%2Fswarmagent-181717?logo=github)](https://github.com/hanmengkai/swarmagent)
[![Gitee](https://img.shields.io/badge/Gitee-hmk__855__admin%2Fswarmagent-C71D23?logo=gitee)](https://gitee.com/hmk_855_admin/swarmagent)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Version](https://img.shields.io/badge/version-2.3.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)

SwarmAgent 是一个小型、可读、可直接运行的 Python 多 Agent 模板。它演示如何把 Supervisor、专业 Agent、OpenAI-compatible 模型、MCP 工具、SSE、文件会话和共享黑板组合成一个完整服务。

它适合教学、原型和二次开发。目前不把自己定位成 LangGraph、AutoGen 或 OpenAI Agents SDK 的替代品，也不承诺未经验证的生产级能力。

## 为什么选择 SwarmAgent

- 核心代码规模小，执行链容易读懂和修改。
- 默认兼容 OpenAI API 格式，可接入 OpenAI、Qwen、DeepSeek 等兼容服务。
- 自带中文 Web UI、SSE 过程事件和文件化会话，克隆后即可调试。
- Agent 身份主要由 `SOUL.md`、`AGENTS.md`、`USER.md` 定义，业务角色容易替换。
- MCP 使用官方 Python SDK 的初始化、工具发现和调用流程。

## 当前能力矩阵

| 能力 | 状态 | 边界 |
|---|---|---|
| Supervisor 委派 | ✅ | `call_agent` 同步委派给专业 Agent |
| 顺序流水线 | ✅ | 成果通过工具结果和黑板传递 |
| 并行任务 | ✅ | 同一模型回合的多个 `spawn_agent` 并发执行，完成后统一返回 |
| SSE 流式输出 | ✅ | token、Agent 切换、工具调用、错误、完成事件 |
| 文件会话 | ✅ | UUID 会话、历史、上下文注入、暂停/恢复信号 |
| 共享黑板 | ✅ | 按 session 保存成果并注入下游 Agent |
| MCP stdio | ✅ | 官方 `mcp` Python SDK，调用前初始化并发现工具 |
| API Key | ✅ | 设置 `SWARM_API_KEY` 后保护全部 `/v1/*` 接口 |
| Redis/SQLite 会话 | ❌ | 配置 Schema 预留，运行时尚未实现 |
| 独立 Router 引擎 | ❌ | 当前路由由 Supervisor 模型决定 |
| 分布式任务队列 | ❌ | 当前任务运行在单进程事件循环中 |
| 完整沙箱/命令执行 | ❌ | 默认没有注册 shell 执行工具 |

## 架构概述

```text
用户 / Web UI
      │ HTTP + SSE
      ▼
Supervisor Agent
      ├── call_agent ─────► Specialist（顺序）
      ├── spawn_agent ────► Specialists（同回合并行）
      │
      ├── Session history / context / signals
      └── Blackboard artifacts
                           │
                           └── MCP tools（官方 SDK / stdio）
```

## 快速开始

要求：Python 3.11+；使用默认 MCP 配置时还需要 Node.js 20+。

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

在 `.env` 中至少配置：

```bash
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_API_KEY=your-api-key
SUPERVISOR_MODEL=qwen-plus
```

打开 `http://localhost:8000`。详细步骤见 [QUICKSTART.md](QUICKSTART.md)。

## API 调用

```bash
curl -N http://localhost:8000/v1/agents/default/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H "X-API-Key: $SWARM_API_KEY" \
  -d '{"message":"先调研，再写一份有依据的方案"}'
```

`SWARM_API_KEY` 未配置时，本地开发不要求鉴权；只要服务绑定到非可信网络，就应配置它。Web UI 的“配置 API Key”按钮只把密钥保存在当前浏览器会话中。

## 并行语义

Supervisor 必须在同一次模型响应里产生多个 `spawn_agent` tool call，这些调用才会并发执行。系统会等待这一组任务全部返回，再把结果交给 Supervisor 聚合。这不是持久化后台队列，进程退出后任务不会继续。

## MCP 语义

运行时通过官方 Python SDK 启动 stdio server，依次执行初始化、工具发现和工具调用，最后关闭会话。默认包装器包括文件读取、网页抓取和 Brave 搜索。第三方 MCP server 的包名、工具名和凭据可能变化，升级依赖后应运行真实 MCP 冒烟测试。

## 安全边界

- 对外部署必须配置 `SWARM_API_KEY`，并在反向代理层启用 HTTPS。
- 外部 session ID 强制为 UUID，不能作为任意文件路径使用。
- 必须审批的操作在超时后默认拒绝；可选审批才允许超时自动继续。
- 当前模板没有用户体系、租户隔离、限流和分布式锁，不应直接作为多租户公网 SaaS。
- Agent 输出和 MCP 内容都应按不可信数据处理。

## 验证

```bash
pip install -r requirements-dev.txt
python tests/test_all.py
python -m pytest tests/test_mvp_contracts.py -q
python -m compileall -q app main.py
```

`test_mvp_contracts.py` 覆盖真实并行时序、MCP SDK 生命周期、审批失败关闭、API Key、UUID 会话边界，以及 `researcher → writer → supervisor` 的确定性端到端协作。

## 文档索引

- [快速启动](QUICKSTART.md)
- [通信协议](docs/communication-protocol.md)
- [黑板机制](docs/blackboard.md)
- [会话系统](docs/sessions.md)
- [SSE 流式事件](docs/streaming.md)
- [MCP Skills](docs/skills.md)
- [贡献指南](CONTRIBUTING.md)

## 路线图

1. MCP 连接池与真实 server 集成测试；
2. 可查询、可取消、可恢复的并行任务；
3. Redis/SQLite 会话后端；
4. OpenTelemetry tracing、用量与成本统计；
5. 用户/租户隔离和限流。

## License

[MIT](LICENSE) © 2026 SwarmAgent Contributors
