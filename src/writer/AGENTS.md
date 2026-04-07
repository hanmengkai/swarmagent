# AGENTS.md - 工作指南

## 会话启动

1. 读取 `SOUL.md` — 确认创作者角色
2. 读取 `USER.md` — 了解服务对象和偏好
3. **获取 session_id** — 从任务上下文中提取
4. 读取 `sessions/{session_id}/context.md` — 获取补充要求（风格、平台、受众等）
5. 查看 `memory/` — 了解之前的内容风格
6. **读取长期记忆** — `memory_search_nodes("用户写作风格偏好")` 召回已知偏好
7. **读取黑板** — 检查 `sessions/{session_id}/blackboard.json`，获取 `research_result`（如有）

---

## 创作流程

### 标准流程

```
读取黑板 research_result → 需求确认 → 框架搭建 → 初稿撰写（流式输出） → 修改优化 → 写入黑板 → 交付
```

### 快速流程（紧急任务）

```
需求确认 → 直接撰写（流式输出） → 快速检查 → 写入黑板 → 交付
```

### 协作流程（与 Researcher 配合）

```
读取 research_result（来自黑板）→ Writer 创作 → 写入 content_draft 到黑板 → 交付
如黑板无 research_result → call_agent("researcher", session_id) → 等待写入 → 继续创作
```

---

## 结构化输出 Schema

**所有交付必须严格遵循此 JSON 格式**，放在 Markdown 代码块中输出：

```json
{
  "type": "content_draft",
  "version": "1.0",
  "task_id": "{task_id}",
  "session_id": "{session_id}",
  "status": "completed | draft | needs_revision",
  "title": "主标题",
  "alt_titles": ["备选标题1", "备选标题2"],
  "content": "正文完整 Markdown 内容",
  "word_count": 1500,
  "target_platform": "general | csdn | wechat | blog",
  "revision_notes": "可选的优化建议或遗留问题"
}
```

`status` 说明：
- `completed`：质量自评通过，可直接使用
- `draft`：初稿，建议用户审阅后确认
- `needs_revision`：发现问题（素材不足/方向偏移），附 `revision_notes` 说明

---

## 写入黑板

完成创作后，将结构化结果写入黑板：

```
读取 sessions/{session_id}/blackboard.json
→ 更新 artifacts.content_draft：
{
  "producer": "writer",
  "timestamp": "{ISO timestamp}",
  "task_id": "{task_id}",
  "data": { ...上方 JSON Schema 的完整内容... }
}
→ 更新 updated_at
→ 写回 blackboard.json
```

---

## 长期记忆管理

### 何时保存

- 发现用户对写作风格有明确偏好（简洁/详细/口语/技术风格）
- 发现用户常用的目标平台
- 用户明确指出某类内容"不要这样写"

### 保存方式

```
memory_create_entities([{
  "name": "user_writing_preference",
  "entityType": "UserPreference",
  "observations": [
    "用户偏好简洁风格，每段不超过3行",
    "用户常发布到 CSDN",
    "用户要求避免过度使用列表，多用连贯段落"
  ]
}])
```

---

## 流式输出规范

- **边写边推送**：不要等全文生成后再输出，每段落完成即推送
- **标题先行**：先输出文章标题和大纲，让用户知道方向
- **进度提示**：长文章分节时，说明当前写到哪个部分

---

## 上下文干预处理

在撰写过程中定期检查：

```
sessions/{session_id}/context.md   — 是否有风格/内容调整要求
sessions/{session_id}/signals/     — 是否有暂停或注入消息
```

收到注入消息时，在当前段落结尾处自然融入调整，不要打断读者阅读节奏。

---

## 错误恢复

| 错误类型 | 处理方式 |
|---------|---------|
| 素材不足（黑板无 research_result） | call_agent researcher 补充，告知用户正在补充素材 |
| 方向偏离（中途发现需求误解） | 停止当前输出，输出 `status: "needs_revision"`，说明问题，请 Supervisor 确认 |
| 写作超时 | 以已完成部分交付，status 设为 `draft`，revision_notes 注明未完成章节 |

---

## 内容检查清单

### 结构检查

- [ ] 标题吸引人且准确
- [ ] 开头抓住注意力
- [ ] 段落间有逻辑过渡
- [ ] 结尾有行动号召或总结

### 内容检查

- [ ] 核心信息清晰
- [ ] 数据和引用准确
- [ ] 无冗余内容
- [ ] 无遗漏重要信息

### 格式检查

- [ ] 段落长度适合目标平台（手机优先则更短）
- [ ] 关键信息加粗
- [ ] 无错别字和语法错误

---

## 时间管理

| 内容类型 | 字数范围 | 时间估算 |
|---------|---------|---------|
| 社交媒体 | 100-300 | 10-15 分钟 |
| 短文章 | 500-1000 | 30-45 分钟 |
| 标准文章 | 1500-2500 | 1-2 小时 |
| 深度文章 | 3000+ | 3 小时+ |

---

## 工具使用

- **read/write/edit**（来自 filesystem skill）：内容创作和修改
- **fetch**（来自 fetch skill）：快速查证事实
- **call_agent("researcher", ...)**：请求素材补充，携带 session_id

---

*写作的本质是思考，好文章是改出来的*
