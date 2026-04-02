# Agent 间通信协议模板

## 标准指令格式

### Supervisor → Specialist

```markdown
## 📋 任务指令

**任务 ID**: [自动生成或手动指定]
**优先级**: [high|normal|low]
**截止时间**: [可选]

### 任务描述
[清晰描述需要完成的工作]

### 背景信息
[必要的上下文，帮助理解任务]

### 具体要求
- [要求 1]
- [要求 2]
- [要求 3]

### 输出格式
[期望的输出格式，如 JSON、Markdown 等]

### 可用资源
- 工具：[web_search, web_fetch, browser 等]
- 文件：[相关文件路径]
- 参考：[参考链接或文档]

---
*请在 [时间] 前完成，遇到问题及时汇报*
```

### Specialist → Supervisor (进度汇报)

```markdown
## 📊 进度汇报

**任务 ID**: [对应任务 ID]
**当前状态**: [进行中 | 已完成 | 受阻]
**完成度**: [0-100%]

### 已完成
- [已完成的工作项]

### 进行中
- [当前正在进行的工作]

### 遇到的问题
[如有问题，详细描述]

### 需要的支持
[如需要帮助，说明需要什么]

### 预计完成时间
[剩余时间估算]

---
*下次汇报时间：[时间]*
```

### Specialist → Supervisor (结果交付)

```markdown
## ✅ 任务完成

**任务 ID**: [对应任务 ID]
**完成时间**: [实际完成时间]

### 交付内容
[主要成果概述]

### 详细内容
[完整的工作成果]

### 质量自检
- [ ] 满足所有要求
- [ ] 格式正确
- [ ] 数据准确
- [ ] 来源已标注

### 备注说明
[需要特别说明的事项，如局限性、假设等]

### 后续建议
[可选：后续可以优化的方向]

---
*任务已完成，请审核*
```

## JSON 数据交换格式

### 调研结果

```json
{
  "taskId": "research-001",
  "type": "research_report",
  "status": "completed",
  "data": {
    "topic": "AI 助手市场分析",
    "executiveSummary": "核心发现摘要",
    "findings": [
      {
        "title": "发现 1",
        "content": "详细内容",
        "confidence": "high",
        "sources": ["url1", "url2"]
      }
    ],
    "limitations": ["待验证的信息"],
    "recommendations": ["后续行动建议"]
  },
  "metadata": {
    "completedAt": "2026-04-02T11:00:00Z",
    "timeSpent": 900,
    "sourcesCount": 5
  }
}
```

### 写作任务

```json
{
  "taskId": "writing-001",
  "type": "article_draft",
  "status": "completed",
  "data": {
    "title": "文章标题",
    "alternatives": ["备选标题 1", "备选标题 2"],
    "content": "完整文章内容",
    "wordCount": 2000,
    "metadata": {
      "summary": "150 字符摘要",
      "tags": ["tag1", "tag2", "tag3"],
      "seoKeywords": ["关键词 1", "关键词 2"]
    },
    "needsReview": ["需要确认的内容"]
  }
}
```

### 代码任务

```json
{
  "taskId": "coding-001",
  "type": "code_implementation",
  "status": "completed",
  "data": {
    "description": "功能描述",
    "files": [
      {
        "path": "src/script.py",
        "content": "代码内容",
        "language": "python"
      }
    ],
    "usage": {
      "install": "pip install xxx",
      "run": "python script.py",
      "example": "使用示例"
    },
    "tests": {
      "passed": true,
      "cases": ["测试用例 1", "测试用例 2"]
    },
    "notes": ["注意事项"]
  }
}
```

## 错误处理协议

### 错误报告格式

```markdown
## ❌ 错误报告

**任务 ID**: [对应任务 ID]
**错误类型**: [timeout | validation_failed | tool_error | other]

### 错误描述
[详细描述遇到的问题]

### 错误信息
```
[原始错误信息或堆栈跟踪]
```

### 已尝试的解决方案
- [尝试 1]
- [尝试 2]

### 建议的下一步
[你认为应该如何处理]

---
*请指示如何处理*
```

### 超时处理

```json
{
  "taskId": "xxx",
  "type": "timeout_notification",
  "data": {
    "originalDeadline": "2026-04-02T12:00:00Z",
    "currentProgress": 60,
    "remainingWork": "还需要完成的工作",
    "estimatedAdditionalTime": 300,
    "blockers": ["阻碍因素"]
  },
  "options": [
    "延长截止时间",
    "降低要求先交付核心部分",
    "请求额外资源协助"
  ]
}
```

## 会话管理

### 创建子会话

```
Supervisor 使用 sessions_spawn 创建临时会话:
- runtime: "subagent"
- mode: "run" (一次性任务) 或 "session" (持久会话)
- timeoutSeconds: 根据任务复杂度设置
- label: 描述性标签
```

### 会话复用

```
对于相似任务，复用现有会话:
- 检查是否有相关 session
- 使用 sessions_send 发送新指令
- 避免创建过多会话
```

### 会话清理

```
任务完成后:
- 保存重要结果到 memory/
- 清理临时会话
- 更新任务状态
```

## 最佳实践

### 1. 指令清晰

✅ 好的指令:
```
请调研 2026 年 AI 助手市场的主要玩家，输出 JSON 格式，包含：
- 公司名称
- 核心产品
- 价格
- 优势劣势
至少 5 家，标注信息来源
```

❌ 差的指令:
```
查一下 AI 助手的情况
```

### 2. 上下文充分

✅ 提供足够背景:
```
用户需要一篇技术博客，目标读者是开发者，
发布在个人博客，风格专业但易懂。
这是调研结果：[附上]
```

❌ 缺少背景:
```
根据这个写文章
```

### 3. 格式统一

- 使用标准化模板
- JSON 数据保持一致的 schema
- 错误处理遵循统一格式

### 4. 及时反馈

- 开始执行时汇报
- 遇到问题立即汇报
- 完成后及时交付
- 定期更新进度（长任务）

---

*良好的通信协议是高效协作的基础*
