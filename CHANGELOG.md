# CHANGELOG

## v2.1.0 - 2026-04-03

**完整多 Agent 协作体系：黑板机制 + 三层记忆 + 错误恢复 + 审批门 + 结构化输出**

### 新增

- **黑板机制**（`sessions/{id}/blackboard.json`）
  - 共享工作区，Agent 间解耦数据传递
  - 新鲜度检查（基于 `timestamp` 字段，默认 30 分钟内复用）
  - 模板文件 `sessions/blackboard.template.json`
  - Parallel 模式支持动态 key 后缀（`research_result_topic_a` 等）
  - 详见 [`docs/blackboard.md`](docs/blackboard.md)

- **三层记忆架构**
  - 短期：上下文窗口（自动管理）
  - 工作：会话黑板（session 内持久）
  - 长期：MCP memory skill（跨 session 持久）
  - Supervisor 启动时自动召回长期记忆：`memory_search_nodes("用户偏好 项目上下文")`
  - 详见 [`docs/memory.md`](docs/memory.md)

- **错误恢复体系**
  - 三道防线：指数退避重试 → 检查点断点续传 → 优雅降级
  - 每个 Agent 均有定义降级输出格式（partial result）
  - 详见 [`docs/error-recovery.md`](docs/error-recovery.md)

- **审批门机制**（`sessions/{id}/signals/`）
  - `research_direction` — 可选，研究方向确认
  - `high_risk_code` — 必须，高风险代码（文件删除/系统命令等）
  - `publish_content` — 可选，内容发布确认
  - 超时自动拒绝（非自动批准），安全优先
  - 详见 [`docs/approval-gates.md`](docs/approval-gates.md)

- **结构化 JSON 输出 Schema**
  - `research_result` — Researcher 输出，含 `confidence`、`caveats` 字段
  - `content_draft` — Writer 输出，含 `seo_metadata`、`word_count` 字段
  - `code_delivery` — Coder 输出，含 `risk_level`、`test_results` 字段
  - `blog_delivery` — Blogger 输出，含 `platforms.csdn`、`platforms.wechat` 字段

- **JSON Schema 验证**（`config/swarm.schema.json`）
  - VS Code 中编辑 `config/swarm.json` 时自动补全和验证
  - `$schema` 字段已配置为本地路径 `"./swarm.schema.json"`

- **Blogger Agent**（`src/blogger/`）
  - 专注博客内容改写与多平台适配（CSDN / 微信公众号）
  - 自动从黑板读取 `research_result` 和 `content_draft`

- **Agent 通信工具**
  - `call_agent` - 同步委派任务给专家 agent
  - `spawn_agent` - 异步并行执行多个子任务
  - 完整的流式事件支持（agent_switch/tool_call/tool_result）

- **MCP Skills 集成**（`config/skills.json`）
  - 动态加载 MCP 服务器作为工具
  - 支持 npx/python/HTTP 三种挂载方式
  - 9 个内置 skill 配置：filesystem、fetch、memory、brave-search、github 等
  - 基于 scope 的权限控制（global/agent-specific）

- **会话控制系统**
  - 暂停/恢复/消息注入信号机制
  - 动态上下文监听（`sessions/{id}/context.md`）
  - API 端点：`pause` / `resume` / `inject` / `context`

- **开源准备**
  - `LICENSE` — MIT License
  - `CONTRIBUTING.md` — 贡献指南（commit 规范、文档标准、本地运行）
  - `VERSION.md` — 版本特性对照表

### 优化

- **Agent AGENTS.md 全面升级**：所有 Agent 均包含黑板读写、记忆管理、错误恢复、检查点逻辑
- **Supervisor AGENTS.md**：启动时初始化黑板、读取长期记忆、分发任务时附带 `blackboard_key`
- **HEARTBEAT.md**：新增检查项——挂起的审批请求、黑板陈旧 artifact
- **通信协议**：任务消息新增 `blackboard_key` 字段，Parallel 模式使用后缀 key
- **variants/agent-creation-guide.md**：模板完整涵盖黑板/记忆/错误恢复/审批门

### 修复

- 移除 `config/openclaw.json`（legacy 文件）
- 修复 `docs/best-practices.md` 中残留的 OpenClaw CLI 引用
- 修复 `examples/pipeline-example.md` 中的 OpenClaw 场景和命令引用
- 修复 `examples/supervisor-example.md` 中的 OpenClaw 产品引用
- 修复 `QUICKSTART.md` 顶部的内部开发日志（非用户文档内容）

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
