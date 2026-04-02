# 流式输出（Streaming Mode）

## 概述

蜂群系统默认启用**流式输出**（Stream Mode），所有 agent 响应以 token 为单位实时推送，而非等待全文生成后一次性返回。

流式输出覆盖两个层面：
- **用户 ↔ Agent**：用户看到 agent 逐字打印响应
- **Agent ↔ Agent**：子 agent 响应流实时传递给 supervisor，supervisor 可边接收边处理

---

## 协议：SSE（Server-Sent Events）

### 接入端点

```
GET  /v1/stream/{session_id}        # 订阅指定会话的流
POST /v1/agents/{agent_id}/chat     # 发起对话（带 stream=true）
```

### 请求示例

```bash
curl -N -X POST http://localhost:3000/v1/agents/supervisor/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "message": "帮我写一篇关于多 Agent 系统的文章",
    "stream": true
  }'
```

### SSE 事件格式

每条事件以 `data: ` 开头，内容为 JSON，以 `\n\n` 分隔：

```
data: {"type":"agent_start","agent_id":"supervisor","session_id":"a1b2c3d4"}

data: {"type":"token","content":"好的","agent_id":"supervisor"}

data: {"type":"token","content":"，我来分析一下这个任务","agent_id":"supervisor"}

data: {"type":"agent_switch","from":"supervisor","to":"researcher","reason":"需要调研资料"}

data: {"type":"tool_call","agent_id":"researcher","tool":"web_search","args":{"query":"2026 多Agent架构"}}

data: {"type":"tool_result","agent_id":"researcher","tool":"web_search","preview":"找到 12 条结果..."}

data: {"type":"token","content":"根据调研结果","agent_id":"researcher"}

data: {"type":"agent_switch","from":"researcher","to":"writer","reason":"资料已充分，开始写作"}

data: {"type":"token","content":"# 多 Agent 系统：2026 年现状与趋势\n\n","agent_id":"writer"}

data: {"type":"done","session_id":"a1b2c3d4","total_tokens":2847,"duration_ms":18230}
```

---

## 事件类型说明

| 事件类型 | 触发时机 | 关键字段 |
|---------|---------|---------|
| `agent_start` | Agent 开始处理 | `agent_id`, `session_id` |
| `token` | 每个输出 token | `content`, `agent_id` |
| `agent_switch` | Agent 间切换 | `from`, `to`, `reason` |
| `tool_call` | 调用工具前 | `tool`, `args` |
| `tool_result` | 工具调用完成 | `tool`, `preview`（首 200 字）|
| `session_context` | 读取到外部注入的上下文 | `source`, `preview` |
| `error` | 发生错误 | `code`, `message`, `recoverable` |
| `done` | 全部完成 | `total_tokens`, `duration_ms` |

---

## 客户端接入

### JavaScript / TypeScript

```typescript
const response = await fetch("http://localhost:3000/v1/agents/supervisor/chat", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "Accept": "text/event-stream",
  },
  body: JSON.stringify({
    session_id: crypto.randomUUID(),
    message: "帮我分析竞品",
    stream: true,
  }),
});

const reader = response.body!.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;

  const lines = decoder.decode(value).split("\n\n");
  for (const line of lines) {
    if (!line.startsWith("data: ")) continue;
    const event = JSON.parse(line.slice(6));

    switch (event.type) {
      case "token":
        process.stdout.write(event.content);
        break;
      case "agent_switch":
        console.log(`\n[切换到 ${event.to}: ${event.reason}]\n`);
        break;
      case "done":
        console.log(`\n\n完成，共 ${event.total_tokens} tokens`);
        break;
    }
  }
}
```

### Python

```python
import httpx
import json

with httpx.stream(
    "POST",
    "http://localhost:3000/v1/agents/supervisor/chat",
    headers={"Accept": "text/event-stream"},
    json={
        "session_id": "a1b2c3d4",
        "message": "写一个Python爬虫示例",
        "stream": True,
    },
    timeout=300,
) as resp:
    for line in resp.iter_lines():
        if not line.startswith("data: "):
            continue
        event = json.loads(line[6:])
        if event["type"] == "token":
            print(event["content"], end="", flush=True)
        elif event["type"] == "done":
            print(f"\n[完成: {event['total_tokens']} tokens]")
```

### Shell（curl + jq）

```bash
curl -sN -X POST http://localhost:3000/v1/agents/supervisor/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"session_id":"test-001","message":"你好","stream":true}' \
| while read -r line; do
    [[ "$line" == data:* ]] || continue
    echo "${line#data: }" | jq -r 'select(.type=="token") | .content' 2>/dev/null
done
```

---

## Agent 间的流式传递

默认情况下，supervisor 调用子 agent 时也使用流式协议，可以在子 agent 输出过程中实时观察进度。

### 配置

```json
{
  "communication": {
    "agentToAgent": {
      "stream": true,
      "streamEvents": ["token", "tool_call", "done"]
    }
  }
}
```

### 对 Supervisor 的影响

Supervisor 的 AGENTS.md 中需要处理流式响应：

```markdown
## 接收子 agent 流式响应

调用子 agent 后，将收到流式事件：
- `token` 事件：子 agent 的实时输出，可选择转发给用户或等待完整结果
- `tool_call` 事件：子 agent 调用工具时，可向用户说明进度
- `done` 事件：子 agent 完成时，获取完整结果并继续后续流程
```

---

## 配置参考

```json
{
  "stream": {
    "enabled": true,
    "protocol": "sse",
    "endpoint": "/v1/stream",
    "events": {
      "token": true,
      "agentSwitch": true,
      "toolCall": true,
      "done": true
    }
  }
}
```

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `enabled` | `true` | 全局开关 |
| `protocol` | `sse` | 传输协议（`sse` 或 `websocket`） |
| `endpoint` | `/v1/stream` | SSE 订阅端点 |
| `events.token` | `true` | 是否推送每个 token |
| `events.agentSwitch` | `true` | 是否推送 agent 切换事件 |
| `events.toolCall` | `true` | 是否推送工具调用事件 |

---

## 关闭流式输出（特殊场景）

如果某个 agent 的下游不支持流式（如写入文件、调用不支持 SSE 的 API），可在调用时关闭：

```json
{
  "call_agent": {
    "agent_id": "coder",
    "stream": false,
    "task": "..."
  }
}
```

---

*流式输出不仅提升体验，也让 agent 协作过程可观测、可干预*
