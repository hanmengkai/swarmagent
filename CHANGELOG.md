# CHANGELOG

## v2.1.0 - 2026-04-03

**核心功能实现：Agent 通信 + MCP 集成 + 会话控制**

### 新增

- **Agent 通信工具**
  - `call_agent` - 同步委派任务给专家 agent
  - `spawn_agent` - 异步并行执行多个子任务
  - 完整的流式事件支持（agent_switch/tool_call/tool_result）

- **MCP Skills 集成**（`app/core/mcp_loader.py`）
  - 动态加载 MCP 服务器作为工具
  - 支持 npx/python/HTTP 三种挂载方式
  - 内置 3 个 MCP 工具：mcp_read_file、mcp_fetch、mcp_search
  - 基于 scope 的权限控制（global/agent-specific）

- **会话控制系统**（`app/session/`）
  - `signal_handler.py` - 暂停/恢复/消息注入
  - `context_injector.py` - 动态上下文监听
  - 新增 API 端点：
    - `POST /v1/sessions/{id}/pause` - 暂停会话
    - `POST /v1/sessions/{id}/resume` - 恢复会话
    - `POST /v1/sessions/{id}/inject` - 注入消息
    - `PUT /v1/sessions/{id}/context` - 更新上下文

- **文档**
  - `QUICKSTART.md` - 快速启动指南
  - 更新所有 agent 的 tools 配置为 MCP 工具

### 优化

- **Agent 执行流程**：每次迭代前检查信号（pause/inject）
- **工具注册**：统一加载 call_agent/spawn_agent/mcp_tools
- **配置简化**：移除未实现的工具，只保留实际可用的

### 修复

- 补全 `app/tools/spawn_agent.py` 实现
- 修复 `app/core/tool_registry.py` 工具加载顺序

---

## v2.0.0 - 2026-04-02

**重构版本：平台无关化 + MCP Skills + 会话体系 + 流式对接**

### 重大变更

- **移除 OpenClaw 依赖**：所有 agent 配置、文档、脚本不再依赖 OpenClaw
- **新增 `config/swarm.json`**：平台无关的主配置，替代 `config/openclaw.json`
- **`config/openclaw.json` 标记为 legacy**：仅保留作为历史参考

### 新增

- **MCP Skills 支持**（`config/skills.json`）
  - 遵循 Model Context Protocol 标准
  - 可直接加载 npm 上的开源 MCP server
  - 内置 9 个常用 skill 配置（filesystem、fetch、memory、brave-search、github 等）
  - 支持 global / agent 专属两级 skill

- **会话体系**（`docs/sessions.md`）
  - 每次交互绑定 session_id（UUID）
  - `sessions/{id}/context.md`：外部注入上下文
  - `sessions/{id}/routing.json`：运行时路由覆盖
  - `sessions/{id}/signals/`：暂停/恢复/消息注入信号
  - 支持 file / redis / sqlite 三种后端

- **流式对接**（`docs/streaming.md`）
  - SSE 协议（`GET /v1/stream/{session_id}`）
  - 事件类型：token、agent_switch、tool_call、tool_result、done
  - Agent 间通信也支持流式传递
  - 附 JS/Python/Shell 接入示例

- **通用 skills 文档**（`docs/skills.md`）
  - MCP 三种挂载方式（npx/python/HTTP）
  - 官方开源 skill 速查表
  - 自定义 skill 开发模板（TS/Python）
  - 环境变量管理方案

### 更新

- **所有 AGENTS.md**：移除 `sessions_send`/`sessions_spawn`（OpenClaw 专有工具），改为通用 `call_agent`/`spawn_agent`；增加 session_id 获取规范和流式输出规范
- **所有 USER.md**：移除 OpenClaw/ClawHub 引用，更新 skill 安装偏好为 MCP
- **`deploy.sh`**：移除 openclaw CLI 调用，重写为通用环境初始化脚本（含 .env.example 生成、.gitignore 生成、配置验证）
- **`docs/deployment.md`**：移除 openclaw CLI 安装步骤，新增多框架接入方式（LangGraph/CrewAI/Claude Code）
- **`docs/communication-protocol.md`**：通信消息格式添加 session_id 字段，新增流式事件格式
- **`docs/quick-reference.md`**：更新所有速查表，新增会话操作/流式/MCP 速查
- **`docs/troubleshooting.md`**：移除 openclaw CLI 排查命令，新增 MCP skill/流式/会话相关故障排查
- **`variants/agent-creation-guide.md`**：更新注册步骤（改为 `config/swarm.json`），新增 AGENTS.md 标准写法要求

---

## v1.0.0 - 2026-04-02

**初始版本**（基于 OpenClaw 生成）

- 4 个核心 Agent（supervisor、researcher、writer、coder）
- 4 种协作模式设计（Supervisor/Router/Pipeline/Parallel）
- 完整文档体系、协作示例、变体模板
- `config/openclaw.json` 配置
- `deploy.sh` 一键部署脚本

---

*遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 格式*
