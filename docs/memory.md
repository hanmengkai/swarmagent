# Memory 分层系统

## 概述

SwarmAgent 采用三层记忆架构，每层有不同的生命周期和用途：

```
┌──────────────────────────────────────────────┐
│  Long-term Memory（长期记忆）                 │
│  MCP memory skill / 跨 session / 30天保留    │
├──────────────────────────────────────────────┤
│  Working Memory（工作记忆）                   │
│  session 内有效 / blackboard + context.md    │
├──────────────────────────────────────────────┤
│  Short-term Memory（短期记忆）               │
│  Agent 上下文窗口 / 会话内消息历史            │
└──────────────────────────────────────────────┘
```

---

## 三层详解

### 1. 短期记忆（Short-term Memory）

**存储位置**：Agent 的 LLM 上下文窗口

**生命周期**：当前 Agent 调用结束即丢失

**用途**：
- 当前任务的推理过程
- 工具调用结果
- 即时对话上下文

**管理**：由框架的 `compaction.threshold` 自动管理（超出后压缩），无需手动干预。

---

### 2. 工作记忆（Working Memory）

**存储位置**：
- `sessions/{session_id}/blackboard.json` — 共享 artifacts
- `sessions/{session_id}/context.md` — 外部注入上下文
- `sessions/{session_id}/checkpoints/` — 任务检查点

**生命周期**：session 结束后自动清理（默认保留 7 天）

**用途**：
- 跨 Agent 传递任务成果（通过黑板）
- 外部注入的背景信息（通过 context.md）
- 任务断点恢复（通过 checkpoints）

**读写规范**：见 [blackboard.md](blackboard.md) 和 [sessions.md](sessions.md)

---

### 3. 长期记忆（Long-term Memory）

**存储位置**：MCP memory skill（`@modelcontextprotocol/server-memory`）

**生命周期**：持久化，默认保留 30 天

**用途**：
- 用户偏好（写作风格、模型选择、格式习惯）
- 项目上下文（技术栈、架构规律、命名规范）
- 领域知识（某主题的调研摘要，避免重复调研）

---

## 长期记忆操作规范

### 保存实体

```
memory_create_entities([{
  "name": "{唯一标识符}",
  "entityType": "{类型}",
  "observations": [
    "具体观察1（一句话，可验证）",
    "具体观察2"
  ]
}])
```

**实体类型参考**：

| entityType | 用途 | 保存时机 |
|-----------|------|---------|
| `UserPreference` | 用户偏好 | 用户明确表达或多次体现 |
| `ProjectContext` | 项目上下文 | 发现项目技术栈/规范 |
| `DomainKnowledge` | 领域知识 | 完成高价值调研 |

### 检索记忆

```
memory_search_nodes("{任务相关关键词}")
```

在**每次会话启动时**，各 Agent 都应召回相关记忆，注入当前任务上下文。

### 更新记忆

当已有记忆与当前观察矛盾时：

```
memory_add_observations([{
  "entityName": "{现有实体名}",
  "observations": ["更新的观察（注明更新时间）"]
}])
```

---

## 何时保存长期记忆

**应该保存**：
- 用户说"我喜欢/不喜欢...风格"
- 发现用户有固定使用的技术栈
- 完成一次高质量的领域调研（摘要级别）
- 用户反复询问同类主题

**不应该保存**：
- 单次任务的中间结果（用黑板）
- 临时性的上下文注入（用 context.md）
- 每次对话的日常内容

---

## 配置

`config/swarm.json` 中的 memory 配置：

```json
"memory": {
  "working": {
    "backend": "session",
    "path": "sessions/{session_id}/working_memory.json",
    "ttl": "session_end"
  },
  "longTerm": {
    "backend": "mcp_memory",
    "skill": "memory",
    "retention": "30d",
    "entities": ["user_preferences", "project_context", "domain_knowledge"]
  }
}
```

---

## 多 Agent 记忆去重策略

多个 Agent 可能保存同类主题的记忆（如 Supervisor、Writer、Blogger 都可能保存"用户写作风格"），需要避免重复和冲突。

### 实体命名规范

| 记忆类型 | 负责 Agent | 实体名前缀 | 示例 |
|---------|-----------|-----------|------|
| 用户写作/风格偏好 | Writer 主负责 | `user_writing_*` | `user_writing_style` |
| 用户博客偏好 | Blogger 主负责 | `user_blog_*` | `user_blog_title_style` |
| 用户技术偏好 | Coder 主负责 | `user_tech_*` | `user_tech_stack` |
| 用户通用偏好 | Supervisor 主负责 | `user_pref_*` | `user_pref_language` |
| 项目上下文 | Coder 主负责 | `project_*` | `project_tech_stack` |
| 领域知识 | Researcher 主负责 | `domain_*` | `domain_ai_frameworks_2026` |

### 保存前检查

在保存新记忆前，先搜索是否已有同名实体：

```
memory_search_nodes("{拟保存实体名}")
├─ 已有相同实体 → memory_add_observations 追加新观察，不新建
└─ 无此实体    → memory_create_entities 创建新实体
```

### 跨 Agent 读写原则

- **读取**：所有 Agent 可以读取任意实体
- **写入**：每类实体有一个"主负责 Agent"，其他 Agent 如需更新，用 `memory_add_observations` 追加，不覆盖

---

*记住用户偏好，是让 Agent 越用越好用的关键*
