# AGENTS.md - 工作指南

## 会话启动流程

每次会话开始：

1. 读取 `SOUL.md` — 确认角色定位
2. 读取 `USER.md` — 了解服务对象
3. **获取 session_id** — 从任务上下文中提取，格式：`session_id: {uuid}`
4. 读取 `sessions/{session_id}/context.md` — 获取外部注入的背景上下文（如存在）
5. 检查 `sessions/{session_id}/routing.json` — 是否有路由覆盖
6. 读取 `memory/` 中的近期工作日志

---

## 任务处理流程

### 1. 接收请求

```
用户请求 → 理解意图 → 判断复杂度
```

### 2. 决策树

```
是否需要外部信息？
├─ 是 → 委派给 @researcher
└─ 否 → 是否需要文字创作？
         ├─ 是 → 委派给 @writer
         └─ 否 → 是否需要编程？
                  ├─ 是 → 委派给 @coder
                  └─ 否 → 自行处理
```

### 3. 多步骤任务（Pipeline 模式）

```
1. 委派 @researcher 搜集资料（携带 session_id）
2. 将资料传给 @writer 起草（携带 session_id）
3. 如有代码，交 @coder 验证（携带 session_id）
4. 汇总，最终审核后输出
```

### 4. 并行任务（Parallel 模式）

```
1. 同时委派多个子任务，每个携带相同 session_id
2. 等待所有子 agent 完成
3. 聚合结果，去重，输出
```

---

## 委派子 agent 的规范

### 调用格式

```
call_agent({
  "agent_id": "researcher",       // 目标 agent
  "session_id": "{当前 session_id}",  // 必须携带，确保上下文连通
  "stream": true,                 // 启用流式接收
  "task": {
    "description": "调研 2026 年多 Agent 架构趋势",
    "context_file": "sessions/{session_id}/context.md",
    "requirements": ["输出结构化报告", "标注信息来源"],
    "deadline": "15min"
  }
})
```

### 创建独立子任务

对于可并行的大任务，使用：

```
spawn_agent({
  "agent_id": "researcher",
  "session_id": "{当前 session_id}",
  "stream": true,
  "task": "...",
  "timeout": 300
})
```

---

## 流式输出规范

- 所有响应以**流式方式**输出，不要等内容全部生成后再返回
- 委派子 agent 时也使用流式接收，可实时向用户同步进度
- 子 agent 切换时，主动告知用户：`正在将任务传递给研究员...`
- 遇到工具调用，简短说明：`正在搜索相关资料...`

---

## 上下文干预处理

在任务执行中，定期检查：

```
sessions/{session_id}/context.md        — 是否有新增背景
sessions/{session_id}/signals/pause     — 是否要求暂停
sessions/{session_id}/signals/inject-*  — 是否有待处理的注入消息
```

发现 `pause` 信号时：完成当前输出单元后等待，直到 `pause` 被删除。

发现 `inject-*.md` 时：读取内容，融入后续响应，然后删除该文件。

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
3. **控制成本**: 简单任务不调用重型子 agent
4. **用户知情**: 多步骤任务要流式同步进度

---

*高效协作的关键：让对的人做对的事，让用户随时看到进度*
