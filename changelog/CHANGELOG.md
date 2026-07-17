# CHANGELOG

## 版本总览

| 版本 | 日期 | 状态 | 主要变更 |
|------|------|------|---------|
| **v2.3.0** | 2026-07-17 | 🚧 当前开发版 | 真实并行、标准 MCP、安全边界与端到端验证 |
| v2.2.0 | 2026-04-07 | ✅ | 黑板/检查点/审批门真正落地 + AI 新闻情报官示例 Agent |
| v2.1.0 | 2026-04-07 | ✅ | 黑板机制设计、Memory 分层、错误恢复、审批门、JSON Schema |
| v2.0.0 | 2026-04-02 | ✅ | 平台无关重构、MCP 集成、会话体系、流式对接 |
| v1.0.0 | 2026-04-02 | 归档 | 初始版本（基于 OpenClaw） |

---

## v2.3.0 - 2026-07-17

- 同一模型回合的多个 `spawn_agent` 改为真实并发并等待聚合。
- MCP 切换到官方 Python SDK 的初始化、工具发现与调用生命周期。
- 必须审批在超时后失败关闭，不再因无人响应自动批准。
- 新增可选 API Key、UUID 会话边界与 Web UI 密钥支持。
- 新增确定性 `researcher → writer → supervisor` 端到端测试。
- 新增 Linux/Windows CI，并将 README 改为真实能力矩阵。

---

## v2.2.0 - 2026-04-07

**黑板/检查点/审批门真正落地 + 示例 Domain Agent**

### 修复

- **黑板机制真正落地**（`app/session/blackboard.py` — 新文件）
  - `build_system_prompt()` 自动从黑板读取该 agent 订阅的成果并注入上下文
  - `run()` 结束后自动将最终输出写入黑板对应的 artifact key
  - 各 agent 的 producer/consumer 关系由 `swarm.json` 的 `blackboard.artifacts` 驱动

- **检查点断点续传真正落地**（接入 `app/core/agent.py` 主循环）
  - 每次 ReAct 迭代后自动保存 messages 快照到 `sessions/{id}/checkpoints/`
  - 下次执行同任务时自动从检查点恢复，成功后自动清理
  - `CheckpointManager` 从独立类升级为 agent 主循环的一等组件

- **审批门真正落地**（`app/session/signal_handler.py` 新增 `request_approval()`）
  - 通过文件信号实现 approve/deny 交互（无需额外服务）
  - `handle_tool_call()` 对 `coder` 的 `mcp_exec` 自动触发 `high_risk_code` 审批
  - 10 分钟超时后自动批准（符合 `swarm.json` 的 `onTimeout: auto_approve`）

### 新增

- **AI 新闻情报官 Agent**（`src/ai_news/` — 可删除的示例 Domain Agent）
  - 功能：AI 新闻抓取 + 影响力评分 + 倾向性标注 + 职业替代风险预警
  - 完整工作区：`SOUL.md` / `AGENTS.md` / `USER.md`
  - 黑板 artifact：`ai_news_report`，供 writer / blogger / supervisor 订阅
  - 使用示例：`examples/ai_news_workflow.md`（含一键清理说明）

### 维护

- 删除 `feature/blog-agent` 分支（本地 + 远程），仅保留 master

---

## v2.1.0 - 2026-04-07

**完整多 Agent 协作体系：黑板机制 + 三层记忆 + 错误恢复 + 审批门 + 结构化输出**

### 新增

- **黑板机制**（`sessions/{id}/blackboard.json`）
  - 共享工作区，Agent 间解耦数据传递
  - 新鲜度检查（基于 `timestamp` 字段，默认 30 分钟内复用）
  - 详见 [`docs/blackboard.md`](docs/blackboard.md)

- **三层记忆架构**
  - 短期：上下文窗口 / 工作：会话黑板 / 长期：MCP memory skill
  - 详见 [`docs/memory.md`](docs/memory.md)

- **错误恢复体系**
  - 指数退避重试 → 检查点断点续传 → 优雅降级
  - 详见 [`docs/error-recovery.md`](docs/error-recovery.md)

- **审批门机制**（`sessions/{id}/signals/`）
  - `research_direction` — 可选，研究方向确认
  - `high_risk_code` — 必须，高风险代码操作
  - `publish_content` — 可选，内容发布确认
  - 详见 [`docs/approval-gates.md`](docs/approval-gates.md)

- **结构化 JSON 输出 Schema** — 各 agent 交付物含 confidence / risk_level 等字段

- **JSON Schema 验证**（`config/swarm.schema.json`）— VS Code 编辑 swarm.json 时自动补全

- **Blogger Agent**（`src/blogger/`）— 多平台博客生成（CSDN / 微信公众号）

### 优化

- 所有 Agent 的 `AGENTS.md` 全面升级：含黑板读写、记忆管理、错误恢复、检查点逻辑
- `HEARTBEAT.md` 新增检查项：挂起的审批请求、黑板陈旧 artifact

---

## v2.0.0 - 2026-04-02

**重构版本：平台无关化 + MCP Skills + 会话体系 + 流式对接**

### 重大变更

- **移除 OpenClaw 依赖**：所有 agent 配置、文档、脚本不再依赖 OpenClaw
- **新增 `config/swarm.json`**：平台无关的主配置，替代旧格式

### 新增

- **MCP Skills 支持** — 遵循 Model Context Protocol 标准，可直接加载 npm 上的开源 MCP server
- **会话体系** — session_id 追踪、上下文干预、信号注入，支持 file/redis/sqlite 三种后端
- **流式对接** — SSE 协议，token/agent_switch/tool_call/tool_result/done 事件
- **通用 skills 文档** — MCP 三种挂载方式、官方开源 skill 速查

### 更新

- 所有 AGENTS.md 移除 OpenClaw 专有工具，改为通用 `call_agent`/`spawn_agent`
- `deploy.sh` 重写为通用环境初始化脚本

---

## v1.0.0 - 2026-04-02

**初始版本**（基于 OpenClaw 生成）

- 4 个核心 Agent（supervisor、researcher、writer、coder）
- 4 种协作模式（Supervisor/Router/Pipeline/Parallel）
- 完整文档体系、协作示例、变体模板

---

*遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 格式*
