# 黑板机制（Blackboard / Environment）

## 概念

黑板是一个**共享工作区**，所有 Agent 都可以向其写入成果（artifacts），并订阅自己需要的内容。

这解决了一个核心问题：Supervisor 不再需要把每个 Agent 的输出手动传递给下一个 Agent，Agent 直接从黑板读取。

```
Researcher → 写入 research_result → 黑板
                                        ↗ Writer 读取 research_result
                                        ↗ Blogger 读取 research_result
                                        ↗ Coder 读取 research_result
```

---

## 文件位置

每个 session 有独立的黑板：

```
sessions/{session_id}/blackboard.json
```

模板文件：

```
sessions/blackboard.template.json
```

Supervisor 在会话开始时检查黑板是否存在，不存在则从模板初始化。

---

## 数据结构

```json
{
  "session_id": "uuid",
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp",
  "pipeline_status": {
    "current_step": "researching | writing | coding | blogging | done",
    "completed_steps": ["researching"],
    "pending_steps": ["writing", "blogging"]
  },
  "artifacts": {
    "research_result": {
      "producer": "researcher",
      "timestamp": "ISO timestamp",
      "task_id": "task-uuid",
      "data": { ...researcher 的结构化输出... }
    },
    "content_draft": null,
    "code_draft": null,
    "blog_draft": null
  }
}
```

---

## Artifact 新鲜度判断

Agent 在读取黑板时，需判断 artifact 是否"新鲜"（可复用）。**实现方式**：

```
读取 blackboard.json 中 artifacts.{key}
1. 如果为 null → 不存在，必须重新生产
2. 检查 timestamp：
   now - artifact.timestamp > 30 分钟 → 过期，重新生产
3. 检查 data.status：
   "partial" 或 "failed" → 质量不足，询问 Supervisor 是否复用
   "completed" 或 "draft" → 可以复用
4. 全部通过 → 直接复用，告知用户："复用本次会话已有的调研结果"
```

**简化实现（在 AGENTS.md 启动步骤中）**：

```
读取 blackboard.json
→ artifacts.research_result 存在 AND timestamp 在 30 分钟内 AND status == "completed"？
  └─ 是 → 直接使用，跳过调研，流式告知用户
  └─ 否 → 正常调用对应 Agent
```

---

## Parallel 模式的动态 Artifact 处理

标准黑板只有 4 个固定 key。当 Parallel 模式需要多个同类型任务时，使用**命名后缀**：

```
research_result_{topic}     — 例如：research_result_langchain, research_result_metagpt
code_draft_{module}         — 例如：code_draft_auth, code_draft_payment
```

### Supervisor 在 Parallel 模式下的操作

```
1. 规划子任务列表，确定每个任务的 blackboard_key
2. 在初始化黑板时，添加对应的动态 key（值为 null）：
   { "artifacts": { "research_result_langchain": null, "research_result_metagpt": null } }
3. spawn_agent 时，在 task.blackboard_key 中传入对应 key
4. 等待条件：循环检查黑板，直到所有动态 key 均非 null
5. 聚合：从黑板读取所有动态 key 的 data，合并输出
```

---

## 流式写入时机

子 Agent 的流式输出**不应实时写入黑板**，只在完成后一次性写入：

```
Agent 流式推送 tokens → 用户实时看到内容
                              ↓
Agent 完成（done 事件） → 构建完整的结构化 Schema → 写入黑板
```

**原因**：黑板是结构化 artifact 存储，流式 token 是展示层。在 `done` 前黑板中的 artifact 为 null，下游 Agent 不会提前读取。

如果任务因中断未到达 `done` 事件，检查点文件（`checkpoints/`）记录已完成步骤，恢复后重新执行并写入黑板。

---

## 写入规范

每个 Agent 完成任务后必须写入黑板，格式：

```json
{
  "producer": "{agent_id}",
  "timestamp": "{当前 ISO timestamp}",
  "task_id": "{task_id}",
  "data": { ...该 Agent 的标准输出 Schema... }
}
```

写入步骤：
1. 读取 `sessions/{session_id}/blackboard.json`
2. 更新对应的 artifact 字段
3. 更新 `updated_at`
4. 写回文件

---

## 订阅关系

```
research_result  →  writer, blogger, coder, supervisor
content_draft    →  blogger, supervisor
code_draft       →  supervisor
blog_draft       →  supervisor
```

Agent 只读取自己订阅的 artifact，不读取无关内容，保持职责边界清晰。

---

## Pipeline 模式下的黑板流转

```
1. Supervisor 初始化黑板，设置 pipeline_status.pending_steps
2. researcher 完成 → 写入 research_result → 更新 pipeline_status.current_step
3. Supervisor 检测到 research_result 写入 → 通知 writer
4. writer 读取 research_result → 完成 → 写入 content_draft
5. blogger 读取 research_result + content_draft → 完成 → 写入 blog_draft
6. Supervisor 读取 blog_draft → 汇总输出
```

---

## Parallel 模式下的黑板流转

```
1. Supervisor spawn 多个 researcher（不同主题）
2. 各 researcher 完成后写入 blackboard（不同 key，如 research_topic_a, research_topic_b）
3. Supervisor 等待所有 pending artifacts 写入完成
4. 从黑板聚合多份结果，汇总输出
```

---

*黑板让 Agent 解耦，让 Supervisor 从"传话筒"变成"指挥官"*
