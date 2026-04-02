# 会话体系（Session System）

## 概述

每次用户与蜂群的交互都对应一个 **Session**，以 UUID 标识。Session 贯穿整个 agent 链路，用于：

- **上下文追踪**：所有 agent 共享同一 session，知道自己在处理哪个会话
- **上下文干预**：外部系统可在会话进行中注入消息、修改路由
- **历史回放**：可按 session_id 还原完整交互历史
- **状态隔离**：不同用户/任务的会话互不干扰

---

## 目录结构

```
sessions/
├── {session_id}/
│   ├── meta.json          # 会话元数据（创建时间、用户、agent 链路）
│   ├── context.md         # 外部注入的上下文（agent 会主动读取）
│   ├── history.jsonl      # 完整消息历史（每行一条 JSON）
│   ├── routing.json       # 路由覆盖（可在运行时切换目标 agent）
│   └── signals/           # 干预信号目录
│       ├── pause          # 存在此文件则暂停
│       ├── resume         # 存在此文件则恢复
│       └── inject-*.md    # 待注入的消息片段
```

---

## meta.json 格式

```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-04-02T10:00:00+08:00",
  "updated_at": "2026-04-02T10:05:23+08:00",
  "user_id": "hanmengkai",
  "channel": "webchat",
  "entry_agent": "supervisor",
  "agent_chain": ["supervisor", "researcher", "writer"],
  "status": "active",
  "tags": ["pipeline", "article-creation"]
}
```

---

## context.md — 上下文注入

这是最常用的干预方式。Agent 在每次会话开始（以及接收新任务时）会读取该文件，将其内容作为背景上下文。

### 格式示例

```markdown
## 注入上下文 [2026-04-02T10:02:00]

本次任务的背景补充：
- 目标读者是企业技术负责人，非开发者
- 文章风格偏向决策层，避免过多代码细节
- 重点强调 ROI 和落地路径

---
```

### 写入方式

直接写入文件即可，agent 会在下一次调用时自动读取：

```bash
# 方式 1：直接写文件
echo "## 补充背景\n请在文章中引用 2026 年 Gartner 报告数据" \
  >> sessions/a1b2c3d4/context.md

# 方式 2：通过 REST API（如果框架支持）
curl -X POST http://localhost:3000/v1/sessions/a1b2c3d4/context \
  -H "Content-Type: text/plain" \
  -d "请将技术深度调低，面向非技术读者"
```

---

## routing.json — 路由覆盖

在会话进行中动态切换目标 agent，无需重新开始对话。

```json
{
  "override": {
    "next_agent": "coder",
    "reason": "用户要求提供代码实现",
    "expires_after": 1
  }
}
```

| 字段 | 说明 |
|------|------|
| `next_agent` | 下一条消息强制路由到此 agent |
| `reason` | 覆盖原因（记录用） |
| `expires_after` | 生效次数，过期后恢复默认路由（-1 表示永久） |

---

## 干预信号（signals/）

### 暂停/恢复

```bash
# 暂停：agent 完成当前操作后等待
touch sessions/a1b2c3d4/signals/pause

# 恢复：删除 pause 并创建 resume
rm sessions/a1b2c3d4/signals/pause
touch sessions/a1b2c3d4/signals/resume
```

### 消息注入

在 agent 当前响应流之间插入一条消息：

```bash
# 创建注入文件（文件名以 inject- 开头）
cat > sessions/a1b2c3d4/signals/inject-001.md << 'EOF'
[系统提示] 用户刚刚提供了补充信息：
文章需要包含一个"适合发朋友圈"的摘要版本，约 150 字。
EOF
```

Agent 会在完成当前 token 输出后读取并处理注入内容，然后删除该文件。

---

## Agent 内部如何使用 session_id

每个 agent 在收到任务时，上下文中会包含当前 session_id：

```
## 当前会话
session_id: a1b2c3d4-e5f6-7890-abcd-ef1234567890
context_file: ./sessions/a1b2c3d4/context.md
```

### AGENTS.md 中的标准流程

```markdown
## 会话启动

1. 从任务上下文中获取 `session_id`
2. 读取 `sessions/{session_id}/context.md` — 获取外部注入的背景
3. 读取 `sessions/{session_id}/routing.json` — 检查是否有路由覆盖
4. 执行任务，定期检查 `signals/` 目录
5. 完成后写入 `sessions/{session_id}/history.jsonl`
```

### 向子 agent 传递 session_id

调用子 agent 时必须携带相同的 session_id：

```markdown
## 子任务委派

call_agent("researcher", {
  "session_id": "{当前 session_id}",
  "task": "调研 2026 年多 Agent 架构趋势",
  "context_file": "sessions/{session_id}/context.md"
})
```

---

## 会话生命周期

```
创建          活跃            完成/超时
  │            │                │
  ▼            ▼                ▼
[pending] → [active] → [idle] → [archived]
              │
              ▼
           [paused]  ← 干预暂停
              │
              ▼
           [active]  ← 恢复
```

| 状态 | 说明 | 触发条件 |
|------|------|---------|
| pending | 已创建，待处理 | session 初始化 |
| active | 正在处理 | agent 响应中 |
| idle | 等待用户回复 | agent 输出完成 |
| paused | 被暂停 | signals/pause 文件存在 |
| archived | 已归档 | 超过 retention 时间或手动归档 |

---

## 会话配置（config/swarm.json）

```json
{
  "sessions": {
    "backend": "file",
    "path": "./sessions",
    "retention": "7d",
    "contextInjection": {
      "enabled": true,
      "watchInterval": 1000
    }
  }
}
```

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `backend` | `file` | 存储后端（`file`、`redis`、`sqlite`） |
| `path` | `./sessions` | 会话文件存储路径 |
| `retention` | `7d` | 会话保留时间，超时后自动归档 |
| `contextInjection.watchInterval` | `1000` | 检查 context.md 变更的间隔（毫秒） |

---

## 典型使用场景

### 场景 1：中途调整写作风格

```bash
# 用户正在等待 writer agent 生成文章时，想补充要求
echo "## 补充：目标平台改为 LinkedIn，使用英文输出" \
  >> sessions/a1b2c3d4/context.md
```

Writer 在下一段输出前会读取并遵循该要求。

### 场景 2：紧急插入信息

```bash
# researcher 正在搜索资料时，用户发来了一个参考链接
cat > sessions/a1b2c3d4/signals/inject-001.md << 'EOF'
[补充资料] 请重点参考这篇报告：
https://example.com/ai-report-2026.pdf
EOF
```

### 场景 3：暂停审查

```bash
# 在 writer 交付草稿后暂停，人工审查后再继续
touch sessions/a1b2c3d4/signals/pause
# ... 人工审查 ...
rm sessions/a1b2c3d4/signals/pause
echo "## 人工审查意见\n第三段论据需要加强，其余可以继续" \
  >> sessions/a1b2c3d4/context.md
touch sessions/a1b2c3d4/signals/resume
```

---

*会话体系让"批量自动化"和"人工干预"得以共存*
