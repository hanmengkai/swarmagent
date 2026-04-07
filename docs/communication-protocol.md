# Agent 间通信协议

## 概述

Agent 间通过结构化消息传递任务。所有消息携带 `session_id`，确保上下文可追踪和干预。

---

## 基础消息格式

### Supervisor → Specialist 指令

```json
{
  "type": "task",
  "task_id": "task-uuid-0001",
  "session_id": "session-uuid-abcd",
  "priority": "normal",
  "from": "supervisor",
  "to": "researcher",
  "deadline": "15min",
  "payload": {
    "description": "调研 2026 年多 Agent 框架对比",
    "context_file": "sessions/session-uuid-abcd/context.md",
    "requirements": [
      "覆盖主流开源框架（LangGraph、CrewAI、AutoGen）",
      "重点关注流式支持和 MCP 集成情况",
      "输出结构化报告，标注来源"
    ],
    "output_format": "json_schema",
    "blackboard_key": "research_result"
  }
}
```

`blackboard_key` 字段告知子 Agent 将成果写入黑板的哪个 artifact key。
Parallel 模式下，不同子任务使用不同的 key，如 `research_result_topic_a`。

### Specialist → Supervisor 进度汇报

```json
{
  "type": "progress",
  "task_id": "task-uuid-0001",
  "session_id": "session-uuid-abcd",
  "from": "researcher",
  "to": "supervisor",
  "progress": 60,
  "status": "in_progress",
  "message": "已完成 LangGraph 和 CrewAI 的调研，正在处理 AutoGen..."
}
```

### Specialist → Supervisor 交付

```json
{
  "type": "delivery",
  "task_id": "task-uuid-0001",
  "session_id": "session-uuid-abcd",
  "from": "researcher",
  "to": "supervisor",
  "status": "completed",
  "payload": {
    "summary": "三大框架均支持流式，但 MCP 集成完善程度不一",
    "content": "...",
    "sources": ["https://...", "https://..."],
    "caveats": ["AutoGen v0.4 文档尚不完整，需持续关注"]
  }
}
```

### 错误上报

```json
{
  "type": "error",
  "task_id": "task-uuid-0001",
  "session_id": "session-uuid-abcd",
  "from": "researcher",
  "to": "supervisor",
  "error": {
    "code": "SEARCH_TIMEOUT",
    "message": "搜索超时，已完成 2/3 的调研",
    "recoverable": true,
    "partial_result": "..."
  }
}
```

---

## 调用方式

### call_agent（同步，流式接收）

```
call_agent({
  "agent_id": "researcher",
  "session_id": "{session_id}",
  "stream": true,
  "task": {
    "description": "...",
    "requirements": [...]
  },
  "timeout": 300
})
```

适用于：需要等待结果再继续的 Pipeline 步骤。

### spawn_agent（异步，并行执行）

```
spawn_agent({
  "agent_id": "researcher",
  "session_id": "{session_id}",
  "stream": true,
  "task": "...",
  "on_complete": "notify_supervisor"
})
```

适用于：可并行的独立子任务（Parallel 模式）。

---

## 流式通信事件

Agent 间通信也支持流式推送，supervisor 可实时跟踪子 agent 状态：

```
event: agent_start
data: {"agent_id":"researcher","task_id":"task-0001","session_id":"abcd"}

event: token
data: {"agent_id":"researcher","content":"正在搜索 LangGraph 文档..."}

event: tool_call
data: {"agent_id":"researcher","tool":"web_search","args":{"query":"LangGraph 2026"}}

event: tool_result
data: {"agent_id":"researcher","tool":"web_search","preview":"找到 8 条相关结果"}

event: done
data: {"agent_id":"researcher","task_id":"task-0001","status":"completed","tokens":1247}
```

---

## Pipeline 信息传递规范

链式传递时，每个 agent 接收上一步输出作为输入：

```json
{
  "from_agent": "researcher",
  "task_id": "task-0001",
  "session_id": "abcd",
  "content": {
    "summary": "执行摘要...",
    "findings": [],
    "sources": []
  }
}
```

Writer 在 AGENTS.md 中处理此格式：接收 `content` 作为写作素材，不需要重新调研。

---

## 超时与重试

| 场景 | 行为 |
|------|------|
| 子 agent 30s 无响应 | Supervisor 主动查询状态 |
| 子 agent 超时（默认 5min） | 收集已有部分结果，通知用户 |
| 子 agent 报错（recoverable） | 携带 partial_result 继续 |
| 子 agent 报错（not recoverable） | Supervisor 自行处理或告知用户 |

---

*结构化通信是蜂群协作的基石*
