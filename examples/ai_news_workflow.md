# AI 新闻情报官 — 使用示例

## 快速上手

### 1. 启动服务
```bash
uvicorn main:app --reload
```

### 2. 创建会话
```bash
SESSION=$(curl -s -X POST http://localhost:8000/v1/sessions | jq -r '.session_id')
echo "Session: $SESSION"
```

### 3. 调用 AI 新闻情报官

#### 日常新闻简报
```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"session_id\": \"$SESSION\",
    \"agent_id\": \"ai_news\",
    \"message\": \"帮我抓取今天最重要的AI新闻，分析影响力和职业替代风险\"
  }"
```

#### SSE 流式接收
```bash
curl -N http://localhost:8000/v1/stream \
  -H "Content-Type: application/json" \
  -d "{
    \"session_id\": \"$SESSION\",
    \"agent_id\": \"ai_news\",
    \"message\": \"重点分析Anthropic和OpenAI最近的动作\"
  }"
```

---

## 多 Agent 联动示例

```
用户 → supervisor:
  "请分析今日AI新闻并写一篇公众号推文"

supervisor 调度:
  1. call_agent(ai_news, "抓取今日AI新闻，生成情报报告")
     → 报告写入黑板 artifact: ai_news_report

  2. call_agent(blogger, "基于黑板中的AI新闻报告，写一篇公众号推文")
     → blogger 从黑板读取 ai_news_report，自动获得新闻内容
```

---

## 职业风险预警输出示例

```
⚠️ 职业替代风险预警 [2026-04-07]

| 职业/技能          | 风险等级 | 触发事件                           | 建议行动                    |
|-------------------|----------|------------------------------------|-----------------------------|
| 初级翻译/本地化     | 🔴 高    | GPT-5 多语言能力大幅提升           | 转型为 AI 辅助翻译编辑       |
| 数据标注员          | 🔴 高    | 合成数据技术成熟，降低标注需求      | 学习数据质量评估、AI评估     |
| 客服/呼叫中心       | 🟡 中    | 语音 AI Agent 商业化加速           | 专注复杂投诉、情感处理       |
| 初级程序员          | 🟡 中    | Cursor/Copilot 生产效率提升300%    | 向架构设计、AI 集成转型      |
| 医学影像诊断        | 🟡 中    | AI 在特定癌症诊断准确率超过医生    | 与 AI 协作，专注复杂病例     |
| 律师/法律研究       | 🟢 低    | AI 擅长检索，但判断需要人工        | 学习 AI 法律工具，提升效率   |
```

---

## 清理说明（还原为干净模板）

如需移除此示例 Agent，执行以下操作：

1. 删除工作区目录:
   ```bash
   rm -rf src/ai_news/
   ```

2. 在 `config/swarm.json` 中删除:
   - `agents.list` 中带有 `"id": "ai_news"` 的整个 JSON 对象
   - `blackboard.artifacts.ai_news_report` 条目
   - `blackboard.subscriptions` 中各 agent 列表里的 `"ai_news_report"`
   - `communication.agentToAgent.allow` 列表中的 `"ai_news"`

3. 删除本示例文件:
   ```bash
   rm examples/ai_news_workflow.md
   ```

完成后项目恢复为原始模板状态，无任何业务逻辑污染。
