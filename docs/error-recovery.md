# 错误恢复与重试机制

## 概述

SwarmAgent 的错误恢复采用三道防线：

```
第一道：自动重试（指数退避）
第二道：检查点恢复（从中断点继续）
第三道：优雅降级（partial 结果 + 用户知情）
```

---

## 重试策略

### 配置（config/swarm.json）

```json
"retryPolicy": {
  "maxAttempts": 3,
  "backoff": "exponential",
  "baseDelaySeconds": 5,
  "maxDelaySeconds": 60,
  "retryOn": ["TIMEOUT", "SEARCH_FAILED", "TOOL_ERROR", "RATE_LIMITED"]
}
```

### 指数退避时间表

| 第几次重试 | 等待时间 |
|-----------|---------|
| 第 1 次（初始） | 立即 |
| 第 2 次 | 5 秒 |
| 第 3 次 | 10 秒 |
| 超过 maxAttempts | 停止重试，进入降级 |

---

## 错误类型与处理

| 错误代码 | 描述 | recoverable | 处理方式 |
|---------|------|-------------|---------|
| `SEARCH_TIMEOUT` | 搜索超时 | true | 换关键词重试 |
| `FETCH_FAILED` | 网页抓取失败 | true | 换备用来源 |
| `TOOL_ERROR` | MCP 工具调用失败 | true | 指数退避重试 |
| `RATE_LIMITED` | API 限速 | true | 等待后重试 |
| `AGENT_NO_RESPONSE` | 子 Agent 无响应 30s | - | 主动查询状态 |
| `AGENT_TIMEOUT` | 子 Agent 超时（5min） | partial | 收集部分结果 |
| `APPROVAL_DENIED` | 审批被拒绝 | false | 取消任务，告知用户 |
| `OUT_OF_SCOPE` | 任务超出能力 | false | 告知用户，建议替代方案 |

---

## 检查点机制

### 写入检查点

在以下时机写入检查点文件 `sessions/{session_id}/checkpoints/checkpoint-{task_id}-{step}.json`：

- Researcher：每轮搜索完成后
- Coder：每个文件实现完成后
- Blogger：每个平台版本完成后

```json
{
  "task_id": "task-uuid-0001",
  "step": "round2_search_complete",
  "timestamp": "ISO timestamp",
  "agent": "researcher",
  "completed_work": {
    "description": "已完成第二轮搜索，覆盖 LangGraph 和 CrewAI",
    "artifacts": ["partial search results for LangGraph", "partial search results for CrewAI"]
  },
  "next_step": "round3_verify_and_compile"
}
```

### 从检查点恢复

任务中断时（进程重启/超时/意外退出）：

```
1. 扫描 sessions/{session_id}/checkpoints/ 目录
2. 按 timestamp 找到最新检查点
3. 读取 next_step 字段
4. 从该步骤继续执行，跳过已完成步骤
5. 流式通知用户："从检查点恢复，继续执行 {step}..."
```

---

## 优雅降级

当 maxAttempts 用尽或遇到 not-recoverable 错误时，不能直接失败，而是：

1. **返回 partial 结果**：已完成的部分仍然有价值
2. **清晰说明缺失内容**：在 `caveats` 字段标注哪些信息未完成
3. **提出补救建议**：告知用户如何手动补充

### Researcher 降级输出

```json
{
  "type": "research_result",
  "status": "partial",
  "confidence": "medium",
  "summary": "完成了 LangGraph 和 CrewAI 的调研，MetaGPT 部分因搜索超时未能完成",
  "key_findings": ["...LangGraph 发现...", "...CrewAI 发现..."],
  "caveats": [
    "MetaGPT 部分未完成（搜索超时，已尝试 3 次）",
    "建议手动补充：https://github.com/geekan/MetaGPT"
  ],
  "full_report": "...已有内容..."
}
```

### Writer 降级输出

```json
{
  "type": "content_draft",
  "status": "draft",
  "title": "已拟定标题",
  "alt_titles": [],
  "content": "...已完成章节...",
  "word_count": 800,
  "target_platform": "general",
  "revision_notes": "第3节和结尾部分未完成（素材不足/超时），建议补充以下内容：..."
}
```

### Coder 降级输出

```json
{
  "type": "code_delivery",
  "status": "partial",
  "risk_level": "low",
  "changes": [
    { "file": "已完成的文件.py", "action": "create", "description": "已实现" }
  ],
  "usage": "已完成部分的使用说明",
  "test_results": "未完成完整测试",
  "approval_required": false,
  "approval_reason": "",
  "revision_notes": "以下模块未完成：xxx。原因：工具执行失败，已重试 3 次。建议手动完成。"
}
```

### Blogger 降级输出

```json
{
  "type": "blog_delivery",
  "status": "draft",
  "platforms": {
    "csdn": { "enabled": true, "content": "...已完成...", "title": "...", "alt_titles": [], "summary": "...", "tags": [], "category": "", "word_count": 1200 },
    "wechat": { "enabled": false }
  },
  "revision_notes": "微信版因素材不足未完成，CSDN 版为草稿，建议审阅后再发布"
}
```

---

## Agent 对话中的错误通知

发生错误时，Agent 应流式告知用户，不要沉默失败：

```
✗ 搜索 "MetaGPT 2026 架构" 超时（第 1/3 次重试，5秒后重试...）
✗ 搜索 "MetaGPT 2026 架构" 超时（第 2/3 次重试，10秒后重试...）
✗ 搜索 "MetaGPT 2026 架构" 超时（已达最大重试次数）

已完成 LangGraph 和 CrewAI 的调研，MetaGPT 部分未能获取。
正在以现有内容生成报告，并在报告中标注缺失内容...
```

---

*错误不可避免，关键是优雅地处理它，让用户始终知道发生了什么*
