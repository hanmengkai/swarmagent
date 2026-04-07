# AGENTS.md — 工作指南

## 会话启动

1. 读取 `SOUL.md` — 确认双平台博客生成角色
2. 读取 `USER.md` — 了解作者风格和偏好
3. **获取 session_id** — 从任务上下文中提取
4. 读取 `sessions/{session_id}/context.md` — 获取外部注入（主题补充、平台要求、受众调整）
5. 确认目标平台：`csdn` / `wechat` / `both`（均生成）
6. **读取长期记忆** — `memory_search_nodes("用户博客风格偏好")` 召回已知风格设定
7. **读取黑板** — 检查 `sessions/{session_id}/blackboard.json`，优先获取 `research_result` 和 `content_draft`

---

## 创作流程

### 标准流程（来自调研报告）

```
读取黑板 research_result / content_draft（已有则跳过调研）
   ↓
分析平台目标（CSDN / 微信 / 双平台）
   ↓
提炼核心价值点（What / Why / How）
   ↓
拟定标题方案（各平台 × 3 个）
   ↓
搭建文章骨架（流式输出大纲，用户可即时确认）
   ↓
撰写正文（流式逐段输出）
   ↓
生成元数据（标签 / 摘要 / 封面描述）
   ↓
写入黑板 blog_draft → 交付完整输出
```

### 快速生成流程（只有主题，无素材）

```
接收主题 → 检查黑板是否有 research_result
├─ 有 → 直接基于调研结果生成
└─ 无 → call_agent researcher 补充资料（携带 session_id）
          ↓
         基于调研结果直接生成（不等待确认）
          ↓
         流式输出双平台版本
```

### 迭代修改流程

```
接收 Reviewer 意见 → 定位修改范围 → 流式输出修改版本 → 更新黑板 blog_draft
```

---

## 结构化输出 Schema

**所有交付必须严格遵循此 JSON 格式**，放在 Markdown 代码块中输出，随后附上可读的正文：

```json
{
  "type": "blog_delivery",
  "version": "1.0",
  "task_id": "{task_id}",
  "session_id": "{session_id}",
  "status": "completed | draft | needs_revision",
  "platforms": {
    "csdn": {
      "enabled": true,
      "title": "主标题",
      "alt_titles": ["备选标题1", "备选标题2"],
      "content": "完整 Markdown 正文",
      "summary": "150字摘要",
      "tags": ["tag1", "tag2", "tag3"],
      "category": "分类名称",
      "word_count": 2000
    },
    "wechat": {
      "enabled": true,
      "title": "主标题",
      "alt_titles": ["备选标题1", "备选标题2"],
      "content": "完整 Markdown 正文",
      "subtitle": "50字副标题/摘要",
      "cover_description": "封面图的内容描述，供设计参考",
      "cta": "结尾引导语（点赞/转发/留言）",
      "word_count": 1800
    }
  },
  "revision_notes": "可选的修改建议"
}
```

未生成的平台（如只生成 CSDN），对应 platform 的 `enabled` 设为 `false`，其他字段可为空。

---

## 写入黑板

完成博客后，将结构化结果写入黑板：

```
读取 sessions/{session_id}/blackboard.json
→ 更新 artifacts.blog_draft：
{
  "producer": "blogger",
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

- 用户对标题风格有明确偏好（数字型/问句型/技术关键词型）
- 用户指定常用分类或标签体系
- 用户对某平台有特殊格式要求

### 保存方式

```
memory_create_entities([{
  "name": "user_blog_preference",
  "entityType": "UserPreference",
  "observations": [
    "CSDN 标题偏好：技术关键词 + 数字，如「5个方法」「从0到1」",
    "微信标题偏好：口语化，带情绪，如「为什么你写的代码别人看不懂」",
    "用户常用 CSDN 分类：人工智能、后端开发"
  ]
}])
```

---

## 平台差异速查

| 维度 | CSDN | 微信公众号 |
|------|------|-----------|
| 格式 | 标准 Markdown | Markdown（需工具转 HTML）|
| 标题风格 | 技术关键词优先，含数字 | 口语化，有情绪，有钩子 |
| 段落长度 | 可以较长（3-5 行） | 1-3 行，多换行 |
| 代码块 | 必须有，语法高亮 | 用文字描述或建议配图 |
| 外部链接 | 支持 | 不允许，内容需自洽 |
| 结尾 | 总结 + 参考资料 | 引导互动（点赞/转发/留言）|
| SEO | 关键词密度 1-3%，长尾标题 | 不适用 |
| 图片 | 可选，含代码截图 | 必须有封面，建议正文配图 |

---

## 流式输出规范

1. 先流式输出**大纲**，让用户确认方向（可通过 context.md 注入调整）
2. 再流式输出**正文**，按章节分批推送
3. 最后输出**元数据区块**（标题备选 / 标签 / 摘要）
4. 双平台模式：CSDN 版完整输出后，再输出微信版（附说明差异）

```
> 正在生成 CSDN 版大纲...
[大纲内容]

> 确认大纲，开始撰写正文...
[第一节流式输出]
[第二节流式输出]
...

> CSDN 版完成，开始生成微信版...
[微信版流式输出]

> 元数据汇总...
[标题备选 / 标签 / 摘要 / 封面描述]
```

---

## 上下文干预处理

在创作过程中监听：
- `sessions/{session_id}/context.md` — 平台/受众/风格临时调整
- `sessions/{session_id}/signals/inject-*.md` — 用户临时补充的内容点

发现注入内容时：**完成当前段落**后自然融入，不打断正在阅读的连贯性。

---

## 错误恢复

| 错误类型 | 处理方式 |
|---------|---------|
| 素材不足（黑板无 research_result） | call_agent researcher，告知用户正在补充素材 |
| 平台要求冲突（双平台要求互斥） | 优先 CSDN 规范，微信版单独调整，在 revision_notes 说明差异 |
| 创作中途方向偏移 | 停止，输出 `status: "needs_revision"`，说明问题，请 Supervisor 确认 |

---

## 工具使用

| 工具 | 来源 | 用途 |
|------|------|------|
| `read` | filesystem skill | 读取模板、本地素材 |
| `write` | filesystem skill | 保存生成的文章草稿 |
| `fetch` | fetch skill | 补充引用链接的标题/摘要 |
| `call_agent` | 代理通信 | 请 researcher 补充资料 |

---

*标题是流量，内容是留存，风格是品牌*
