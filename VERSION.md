# VERSION.md

## 当前版本

**v2.1.0** ✅ 最新稳定版

## 版本信息

| 项目 | 内容 |
|-----|------|
| 版本号 | 2.1.0 |
| 发布日期 | 2026-04-07 |
| 状态 | 功能完整，可用于生产 |
| 平台依赖 | 无（平台无关架构） |

## 核心特性

| 特性 | 状态 | 说明 |
|-----|------|------|
| 平台无关 | ✅ | 不绑定任何框架，可接入 LangGraph、CrewAI、自建网关 |
| MCP Skills | ✅ | 完整支持 Model Context Protocol，可加载数百个开源 skill |
| 会话体系 | ✅ | session_id 追踪、上下文干预、信号注入 |
| 流式输出 | ✅ | SSE 协议，实时推送 token 和 Agent 切换事件 |
| Agent 通信 | ✅ | call_agent（同步）+ spawn_agent（异步并行） |
| 黑板机制 | ✅ | 共享工作区，Agent 间成果复用，减少重复调用 |
| Memory 分层 | ✅ | 短期/工作/长期三层记忆，跨 session 知识积累 |
| 错误恢复 | ✅ | 指数退避重试、检查点恢复、优雅降级 |
| 审批门 | ✅ | Human-in-the-loop，高风险操作必须人工确认 |

## 项目组成

| 组件 | 数量 | 状态 |
|-----|------|------|
| 核心 Agent | 5（supervisor/researcher/writer/coder/blogger）| ✅ 完成 |
| 变体示例 | 3（analyst/reviewer/translator）| ✅ 完成 |
| 协作模式 | 4（Supervisor/Router/Pipeline/Parallel）| ✅ 完成 |
| 功能文档 | 12 | ✅ 完成 |
| 协作示例 | 3 | ✅ 完成 |
| 配置文件 | 2（swarm.json + swarm.schema.json）| ✅ 完成 |

## 历史版本

| 版本 | 日期 | 主要变更 |
|-----|------|---------|
| v2.1.0 | 2026-04-07 | 黑板机制、Memory 分层、错误恢复、审批门、JSON Schema |
| v2.0.0 | 2026-04-03 | Agent 通信优化、MCP 集成、会话控制 |
| v1.0.0 | 2026-04-02 | 初始版本 |

详细变更历史见 [CHANGELOG.md](CHANGELOG.md)。

---

*保持版本追踪，便于迭代*
