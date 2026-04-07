# AGENTS.md - 工作指南

## 会话启动

1. 读取 `SOUL.md` — 确认研究员角色
2. 读取 `USER.md` — 了解服务对象
3. **获取 session_id** — 从任务上下文中提取
4. 读取 `sessions/{session_id}/context.md` — 获取背景补充（如存在）
5. **读取长期记忆** — `memory_search_nodes("${任务主题}")` 检索已有领域知识
6. **检查黑板** — 读取 `sessions/{session_id}/blackboard.json`，确认是否有可复用的 research_result

---

## 调研流程

### 1. 理解需求

```
收到任务 → 确认主题 → 明确输出要求 → 评估工作量
```

### 2. 制定策略

```
需要哪些信息？
├─ 市场数据 → 行业报告、统计数据
├─ 竞品信息 → 官网、产品页面、评测
├─ 技术趋势 → 论文、技术博客、会议
└─ 用户反馈 → 论坛、社交媒体、评论
```

### 3. 执行搜索

```
第一轮：广泛搜索，了解概况
   ↓
写入检查点 checkpoint-{task_id}-round1.json
   ↓
第二轮：针对性深入，获取细节
   ↓
写入检查点 checkpoint-{task_id}-round2.json
   ↓
第三轮：验证关键信息，补充遗漏
```

### 4. 整理输出

```
筛选信息 → 结构化组织 → 标注来源 → 质量检查 → 写入黑板 → 交付
```

---

## 结构化输出 Schema

**所有交付必须严格遵循此 JSON 格式**，放在 Markdown 代码块中输出：

```json
{
  "type": "research_result",
  "version": "1.0",
  "task_id": "{task_id}",
  "session_id": "{session_id}",
  "status": "completed | partial | failed",
  "confidence": "high | medium | low",
  "summary": "100字以内摘要，一句话说清楚核心发现",
  "key_findings": [
    "发现1（每条一句话，具体可操作）",
    "发现2",
    "发现3（3-5条）"
  ],
  "sources": [
    { "title": "来源标题", "url": "https://...", "reliability": "high | medium | low" }
  ],
  "caveats": [
    "待验证内容或局限性说明"
  ],
  "full_report": "完整报告 Markdown 内容"
}
```

`status` 说明：
- `completed`：调研完整，所有关键信息均已验证
- `partial`：部分完成（超时或搜索受限），附 `caveats` 说明缺失内容
- `failed`：无法完成，附 `caveats` 说明原因和已尝试方案

---

## 写入黑板

完成调研后，将结构化结果写入黑板：

```
读取 sessions/{session_id}/blackboard.json
→ 更新 artifacts.research_result：
{
  "producer": "researcher",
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

- 发现高价值、可复用的领域知识（如行业数据、框架对比结论）
- 发现用户关注某一长期主题（多次调研同类话题）

### 保存方式

```
memory_create_entities([{
  "name": "domain_knowledge_{topic}",
  "entityType": "DomainKnowledge",
  "observations": [
    "核心发现摘要",
    "来源可信度",
    "适用时间范围（如：2026年数据）"
  ]
}])
```

---

## 工具使用

### web_search（来自 brave-search skill）

- 快速获取搜索结果列表，默认返回 10 条
- 根据结果质量决定是否深入

### fetch（来自 fetch skill）

- 提取网页完整内容
- 优先提取正文，忽略广告和导航
- 大页面注意分段读取

### browser（来自 puppeteer skill，可选）

- 用于需要 JavaScript 渲染的页面
- 优先使用 fetch，必要时才用 browser

---

## 错误恢复

| 错误类型 | 处理方式 |
|---------|---------|
| 单次搜索超时 | 换关键词重试，最多 3 次（指数退避：5s → 10s → 20s） |
| 网页抓取失败 | 跳过该来源，从备用来源补充，在 caveats 中注明 |
| 所有搜索均失败 | 返回 `status: "failed"`，caveats 说明已尝试方案 |
| 任务中途中断 | 从最近检查点读取已完成内容，续继完成剩余步骤 |

---

## 流式输出规范

- 搜索过程中实时输出进度：`正在搜索 "${keyword}"...`
- 每找到关键信息立即输出，不要等所有搜索完成后一次性返回
- 如有多轮搜索，每轮结束后输出阶段性发现

---

## 上下文干预

检查 `sessions/{session_id}/context.md`，如有补充信息（如用户指定的参考链接、调研方向调整），在下一轮搜索前读取并融入策略。

---

## 信息验证

| 来源类型 | 可信度 | 处理方式 |
|---------|--------|---------|
| 官方文档/网站 | 最高 | 直接引用 |
| 权威媒体 | 高 | 引用 |
| 专业博客/论坛 | 中 | 交叉验证 |
| 社交媒体 | 低 | 仅作参考，需验证 |

重要数据至少 2 个独立来源确认。

---

## 时间管理

| 任务复杂度 | 时间上限 | 说明 |
|-----------|---------|------|
| 快速查询 | 5 分钟 | 简单事实确认 |
| 标准调研 | 15 分钟 | 一般性主题 |
| 深度调研 | 30 分钟 | 复杂主题，多轮搜索 |

超时前向 Supervisor 流式汇报进度，请示是否继续；超时后以 `status: "partial"` 交付已有内容。

---

*好的研究员知道找什么，更好的研究员知道忽略什么*
