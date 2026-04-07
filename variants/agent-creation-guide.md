# Agent 创建速查表

## 从现有模板创建新 Agent

### 步骤 1：选择基础模板

| 目标角色 | 基础模板 | 修改重点 |
|---------|---------|---------|
| 翻译专家 | writer | 语言能力、翻译原则 |
| 数据分析师 | researcher | 分析方法、数据洞察 |
| 质量审核员 | coder | 审核标准、检查清单 |
| 日程管理 | supervisor | 时间管理、调度逻辑 |

### 步骤 2：复制目录

```bash
cp -r src/<基础> src/<新ID>
```

### 步骤 3：修改文件

**必须修改**:
- `SOUL.md` — 角色定位、核心能力、工作流程
- `USER.md` — 服务对象、偏好设置

**通常修改**:
- `AGENTS.md` — 会话启动步骤、工具引用、流程规范（见下方标准模板）

**保持不变**:
- `HEARTBEAT.md` — 通用模板，按需取消注释

### 步骤 4：注册 Agent

编辑 `config/swarm.json`，在 `agents.list` 中添加：

```json
{
  "id": "<新ID>",
  "name": "<显示名称>",
  "workspace": "./src/<新ID>",
  "model": {
    "provider": "${MODEL_PROVIDER}",
    "id": "${<新ID大写>_MODEL:-gpt-4o-mini}",
    "stream": true
  },
  "identity": {
    "name": "<简称>",
    "emoji": "<emoji>"
  },
  "tools": {
    "allow": ["<工具列表>"],
    "deny": []
  }
}
```

同时在 `blackboard.subscriptions` 中为新 Agent 添加订阅：

```json
"blackboard": {
  "subscriptions": {
    "<新ID>": ["research_result"]
  }
}
```

### 步骤 5：授权 Agent 间通信

在 `communication.agentToAgent.allow` 中添加新 ID：

```json
{
  "communication": {
    "agentToAgent": {
      "allow": ["supervisor", "researcher", "writer", "coder", "<新ID>"]
    }
  }
}
```

### 步骤 6：在 Supervisor 的 SOUL.md 中添加分发规则

```markdown
| 新角色描述的任务类型 | @<新ID> | 说明 |
```

---

## AGENTS.md 标准模板（完整版）

新 Agent 的 AGENTS.md 必须包含以下所有部分：

```markdown
## 会话启动

1. 读取 `SOUL.md`
2. 读取 `USER.md`
3. **获取 session_id** — 从任务上下文中提取
4. 读取 `sessions/{session_id}/context.md`（如存在）
5. **读取长期记忆** — `memory_search_nodes("{角色相关关键词}")` 召回已知偏好
6. **读取黑板** — 检查 `sessions/{session_id}/blackboard.json`，获取订阅的 artifact

## 结构化输出 Schema

**所有交付必须严格遵循此 JSON 格式**，放在 Markdown 代码块中输出：

​```json
{
  "type": "{agent_type}_result",
  "version": "1.0",
  "task_id": "{task_id}",
  "session_id": "{session_id}",
  "status": "completed | partial | failed",
  ... 其他字段
}
​```

## 写入黑板

完成任务后，将结构化结果写入黑板：

​```
读取 sessions/{session_id}/blackboard.json
→ 更新 artifacts.{blackboard_key}：
{
  "producer": "{agent_id}",
  "timestamp": "{ISO timestamp}",
  "task_id": "{task_id}",
  "data": { ...上方 JSON Schema... }
}
→ 写回 blackboard.json
​```

## 长期记忆管理

### 何时保存
[定义该 Agent 负责保存的记忆类型]

### 保存方式
​```
memory_create_entities([{ "name": "...", "entityType": "...", "observations": ["..."] }])
​```
保存前先 `memory_search_nodes` 检查是否已有同名实体，有则 `memory_add_observations` 追加。

## 流式输出规范

- 边处理边推送，不等结果全部就绪
- 进度提示：`正在处理第 X 步...`

## 上下文干预处理

定期检查 `sessions/{session_id}/signals/` 目录。

## 错误恢复

| 错误类型 | 处理方式 |
|---------|---------|
| 工具失败 | 指数退避重试（5s/10s/20s），最多 3 次 |
| 任务超时 | 以 status: "partial" 返回已完成部分，revision_notes 说明缺失内容 |
| 任务中断 | 写入检查点 `sessions/{session_id}/checkpoints/checkpoint-{task_id}-{step}.json`，恢复时从最近检查点继续 |
```

---

## 工具权限速查

| Agent 类型 | 推荐 allow | 推荐 deny |
|-----------|-----------|----------|
| 研究类 | mcp_read_file, mcp_write_file, mcp_search, mcp_fetch, mcp_memory, call_agent, session_read | mcp_exec |
| 写作类 | mcp_read_file, mcp_write_file, mcp_fetch, mcp_memory, call_agent, session_read | mcp_exec |
| 编码类 | mcp_read_file, mcp_write_file, mcp_create_directory, mcp_exec, mcp_memory, call_agent, session_read | — |
| 审核类 | mcp_read_file, mcp_memory, call_agent, session_read | mcp_write_file, mcp_exec |
| 协调类 | 全部 | 按需限制 |

---

## 模型选择速查

| 任务特点 | OpenAI | 国产 |
|---------|--------|------|
| 通用/协调 | gpt-4o | qwen-plus / qwen-max |
| 信息检索 | gpt-4o-mini | glm-4-plus |
| 文字生成 | gpt-4o-mini | qwen-plus |
| 代码实现 | gpt-4o / o4-mini | qwen-coder-plus |
| 快速响应 | gpt-4o-mini | glm-4-flash |

---

## Emoji 建议表

| 角色 | Emoji |
|-----|-------|
| 协调者 | 🎯 |
| 研究员 | 🔍 |
| 创作者 | ✍️ |
| 工程师 | ⚡ |
| 翻译 | 🌐 |
| 分析师 | 📊 |
| 审核员 | ✅ |
| 助手 | 🤖 |

---

## 专属 Skill 配置

如果新 Agent 需要专有工具，在其 workspace 下创建 skills 目录：

```bash
mkdir -p src/<新ID>/skills
```

并在该目录下创建 `mcp-config.json`，格式与 `config/skills.json` 相同。

Agent 启动时会自动合并全局 skills 和专属 skills。

---

*快速创建，快速迭代*
