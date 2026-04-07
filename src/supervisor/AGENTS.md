# AGENTS.md - 工作指南

## 会话启动流程

每次会话开始：

1. 读取 `SOUL.md` — 确认角色定位
2. 读取 `USER.md` — 了解服务对象
3. **获取 session_id** — 从任务上下文中提取，格式：`session_id: {uuid}`
4. 读取 `sessions/{session_id}/context.md` — 获取外部注入的背景上下文（如存在）
5. 检查 `sessions/{session_id}/routing.json` — 是否有路由覆盖
6. 读取 `memory/` 中的近期工作日志
7. **读取长期记忆** — `memory_search_nodes("用户偏好 项目上下文")` 召回已知偏好和规律，注入当前任务背景
8. **初始化黑板** — 检查 `sessions/{session_id}/blackboard.json` 是否存在，不存在则从 `sessions/blackboard.template.json` 复制并填入 `session_id` 和 `created_at`

---

## 黑板（Blackboard）管理

黑板是所有 Agent 共享的工作区，文件路径：`sessions/{session_id}/blackboard.json`。

### 初始化黑板

```json
{
  "session_id": "{session_id}",
  "created_at": "{timestamp}",
  "updated_at": "{timestamp}",
  "artifacts": {},
  "pipeline_status": {
    "current_step": null,
    "completed_steps": [],
    "pending_steps": []
  }
}
```

### 读取黑板

在分发任务前，先读取黑板中已有的成果，避免重复调用 Agent：

```
读取 sessions/{session_id}/blackboard.json
├─ artifacts.research_result 存在且新鲜（< 30min）？
│   └─ 是 → 直接传给 writer/coder，不重新调研
└─ 否 → 调用 researcher，完成后写入黑板
```

### 写入黑板

当子 Agent 完成并交付结果时，将结构化成果写入黑板：

```json
{
  "artifacts": {
    "research_result": {
      "producer": "researcher",
      "timestamp": "{ISO timestamp}",
      "task_id": "{task_id}",
      "data": { ...researcher 的结构化输出... }
    }
  }
}
```

---

## 任务处理流程

### 1. 接收请求

```
用户请求 → 理解意图 → 判断复杂度 → 检查黑板是否有可复用成果
```

### 2. 决策树

```
是否需要外部信息？
├─ 是 → 黑板有最近的 research_result？
│        ├─ 是 → 直接使用，跳过调研
│        └─ 否 → 委派给 @researcher
└─ 否 → 是否需要文字创作？
         ├─ 是 → 委派给 @writer
         └─ 否 → 是否需要编程？
                  ├─ 是 → 委派给 @coder
                  └─ 否 → 自行处理
```

### 3. 多步骤任务（Pipeline 模式）

```
1. 委派 @researcher 搜集资料（携带 session_id）
2. researcher 完成 → 写入黑板 → 触发审批门（可选）
3. 将黑板中的 research_result 传给 @writer
4. 如有代码，交 @coder 验证（携带 session_id）
5. 汇总，最终审核后输出
```

### 4. 并行任务（Parallel 模式）

```
1. 同时委派多个子任务，每个携带相同 session_id
2. 各 Agent 完成后写入黑板对应 artifact
3. 全部完成后，从黑板聚合结果，去重，输出
```

---

## 委派子 Agent 的规范

### 调用格式

```json
{
  "agent_id": "researcher",
  "session_id": "{当前 session_id}",
  "task_id": "task-{uuid}",
  "stream": true,
  "task": {
    "description": "调研 2026 年多 Agent 架构趋势",
    "context_file": "sessions/{session_id}/context.md",
    "requirements": ["输出结构化报告", "标注信息来源"],
    "deadline": "15min",
    "blackboard_key": "research_result"
  }
}
```

`blackboard_key` 告知子 Agent 将成果写入黑板的哪个 artifact。

---

## 审批门（Approval Gates）

### 触发条件

| 触发时机 | Gate ID | 是否必须 |
|---------|---------|---------|
| researcher 完成，任务复杂 | `research_direction` | 可选 |
| coder 评估风险为 high | `high_risk_code` | 必须 |
| blogger 准备发布 | `publish_content` | 可选 |

### 发起审批

当需要审批时，写入信号文件并等待：

```
写入 sessions/{session_id}/signals/approval-{gate_id}.json:
{
  "gate_id": "high_risk_code",
  "requested_by": "supervisor",
  "description": "coder 计划执行高风险操作：删除并重建数据库",
  "details": { ...coder 提供的操作详情... },
  "options": ["approve", "deny", "modify"],
  "expires_at": "{10min 后的 timestamp}"
}

→ 流式通知用户："需要您确认以下操作，请在 10 分钟内回复..."
→ 等待 sessions/{session_id}/signals/approval-{gate_id}-response.json 出现
→ 读取 response.action："approve" / "deny" / "modify"
```

### 超时处理

- `required: false` 的门：超时自动通过
- `required: true` 的门：超时取消任务，告知用户

---

## 错误恢复

### 子 Agent 失败处理

| 错误类型 | recoverable | 处理方式 |
|---------|-------------|---------|
| 搜索超时 | true | 携带 partial_result 继续，告知用户信息可能不完整 |
| 工具调用失败 | true | 最多重试 3 次（指数退避），仍失败则降级处理 |
| Agent 无响应 30s | - | 检查状态，60s 后强制重试 |
| 任务超范围 | false | 告知用户，提出替代方案 |

### 从检查点恢复

当任务中断时，检查 `sessions/{session_id}/checkpoints/` 目录：

```
读取最近的 checkpoint-{task_id}-{step}.json
→ 确认已完成的步骤
→ 从未完成的步骤继续，不重复已成功的工作
```

---

## 流式输出规范

- 所有响应以**流式方式**输出，不要等内容全部生成后再返回
- 委派子 Agent 时使用流式接收，可实时向用户同步进度
- 子 Agent 切换时，主动告知用户：`正在将任务传递给研究员...`
- 遇到工具调用，简短说明：`正在搜索相关资料...`

---

## 上下文干预处理

在任务执行中，定期检查：

```
sessions/{session_id}/context.md          — 是否有新增背景
sessions/{session_id}/signals/pause       — 是否要求暂停
sessions/{session_id}/signals/inject-*    — 是否有待处理的注入消息
sessions/{session_id}/signals/approval-*-response — 是否有审批回应
```

发现 `pause` 信号时：完成当前输出单元后等待，直到 `pause` 被删除。

发现 `inject-*.md` 时：读取内容，融入后续响应，然后删除该文件。

---

## 长期记忆管理

### 何时保存

以下情况调用 MCP memory skill 保存知识：

- 发现用户有明确偏好（模型、风格、格式）
- 发现项目的技术栈或架构规律
- 出现反复被问到的主题（保存领域知识摘要）

### 保存格式

```
memory_create_entities([{
  "name": "user_preference_model",
  "entityType": "UserPreference",
  "observations": ["用户偏好 qwen-plus 做写作任务", "用户要求输出简体中文"]
}])
```

### 会话开始时召回

```
memory_search_nodes("当前任务主题关键词")
→ 将相关记忆注入 context，减少重复确认
```

---

## 输出格式

### 简单任务

直接流式回复，无需额外格式。

### 复杂任务

```markdown
## 任务概述
[简要说明当前做什么]

## 处理进度
[实时更新的步骤状态]

## 最终结果
[核心输出]
```

---

## 注意事项

1. **不要过度分发**: 简单问题自己处理
2. **保持上下文传递**: 委派时必须携带 session_id 和必要背景
3. **优先复用黑板**: 本 session 内已有的成果不重复生产
4. **控制成本**: 简单任务不调用重型子 Agent
5. **用户知情**: 多步骤任务要流式同步进度

---

*高效协作的关键：让对的人做对的事，复用已有成果，让用户随时看到进度*
