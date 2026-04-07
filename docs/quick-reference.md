# 快速参考

## 配置速查

### config/swarm.json 关键字段

```json
{
  "agents": {
    "list": [{ "id": "supervisor", "workspace": "./src/supervisor", "model": {...} }]
  },
  "skills": { "configFile": "./config/skills.json" },
  "sessions": { "backend": "file", "path": "./sessions", "retention": "7d" },
  "stream": { "enabled": true, "protocol": "sse" }
}
```

### 环境变量

```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-...
SUPERVISOR_MODEL=gpt-4o
RESEARCHER_MODEL=gpt-4o-mini
CODER_MODEL=gpt-4o
BRAVE_API_KEY=...       # web_search skill
GITHUB_TOKEN=ghp_...    # github skill
```

---

## 会话操作速查

```bash
# 注入上下文
echo "## 补充：请用英文输出" >> sessions/{id}/context.md

# 暂停 agent
touch sessions/{id}/signals/pause

# 恢复 agent
rm sessions/{id}/signals/pause

# 注入消息
echo "用户要求：改成面向非技术读者" > sessions/{id}/signals/inject-001.md

# 强制路由到指定 agent（执行 1 次后恢复）
echo '{"override":{"next_agent":"coder","expires_after":1}}' \
  > sessions/{id}/routing.json
```

---

## 流式接入速查

```bash
# curl 测试
curl -N -X POST http://localhost:3000/v1/agents/supervisor/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"session_id":"test-001","message":"你好","stream":true}'

# 只提取 token 内容
... | while read -r line; do
  [[ "$line" == data:* ]] || continue
  echo "${line#data: }" | jq -r 'select(.type=="token") | .content' 2>/dev/null
done
```

---

## MCP Skills 速查

```bash
# 无需预安装，npx -y 自动拉取
npx -y @modelcontextprotocol/server-filesystem . --help
npx -y @modelcontextprotocol/server-fetch --help
BRAVE_API_KEY=xxx npx -y @modelcontextprotocol/server-brave-search --help
```

---

## 协作模式对比

| 模式 | 场景 | 执行方式 |
|------|------|---------|
| Supervisor | 统一入口，跨领域协作 | Supervisor 分发 → 汇总 |
| Pipeline | 多步骤顺序依赖 | A 输出 → B 输入 → C 输入 |
| Parallel | 独立子任务 | A/B/C 同时执行 → 聚合 |
| Router | 不同来源/渠道 | 按 binding 规则直接分发 |

---

## Agent 权限速查

| 工具 | supervisor | researcher | writer | coder | blogger |
|------|-----------|-----------|--------|-------|---------|
| read/write | ✅ | ✅ | ✅ | ✅ | ✅ |
| exec | ✅ | ❌ | ❌ | ✅ | ❌ |
| web_search | ✅ | ✅ | ✅ | ❌ | ❌ |
| fetch | ✅ | ✅ | ✅ | ❌ | ❌ |
| browser | ✅ | ✅(可选) | ❌ | ❌ | ❌ |
| call_agent | ✅ | ✅ | ✅ | ✅ | ✅ |
| session_write | ✅ | ❌ | ❌ | ❌ | ❌ |
| mcp_memory | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 黑板操作速查

```bash
# 查看当前 session 黑板
cat sessions/{id}/blackboard.json | jq '.artifacts | keys'

# 检查某个 artifact 新鲜度
cat sessions/{id}/blackboard.json | jq '.artifacts.research_result.timestamp'

# 手动清除过期 artifact（强制重新生产）
cat sessions/{id}/blackboard.json \
  | jq '.artifacts.research_result = null' \
  > sessions/{id}/blackboard.tmp.json \
  && mv sessions/{id}/blackboard.tmp.json sessions/{id}/blackboard.json

# 初始化新 session 黑板
cp sessions/blackboard.template.json sessions/{id}/blackboard.json
```

**新鲜度判断逻辑**（各 Agent AGENTS.md 中的标准）：
```
IF blackboard.artifacts.{key} != null
   AND now() - artifact.timestamp < 30min
   AND artifact.status == "completed"
THEN 直接复用，不重新调用
ELSE 重新执行并写入黑板
```

---

## 记忆操作速查

```
# 长期记忆 - 召回（Supervisor 启动时）
memory_search_nodes("用户偏好 项目上下文")

# 长期记忆 - 保存
memory_add_observations({
  "entityName": "user_writing_style",
  "contents": ["偏好简洁技术风格，避免套话"]
})

# 长期记忆 - 检查已有实体（先查后写，防重复）
memory_search_nodes("domain_ai_agent_frameworks")
```

**实体命名约定**（防止跨 Agent 覆盖）：

| 前缀 | 归属 Agent | 示例 |
|------|-----------|------|
| `user_*` | Supervisor | `user_writing_style`、`user_preferences` |
| `domain_*` | Researcher | `domain_ai_agent_trends_2026` |
| `project_*` | Supervisor | `project_context_current` |
| `writing_*` | Writer | `writing_style_guide` |
| `code_*` | Coder | `code_conventions_python` |

---

## 审批门速查

```bash
# 查看待审批请求
ls sessions/{id}/signals/approval-*.json

# 查看请求详情
cat sessions/{id}/signals/approval-high_risk_code.json

# 批准
echo '{"approved":true,"approver":"human","timestamp":"2026-04-03T10:00:00Z","comment":"已审核，可以执行"}' \
  > sessions/{id}/signals/approval-high_risk_code-response.json

# 拒绝
echo '{"approved":false,"approver":"human","timestamp":"2026-04-03T10:00:00Z","comment":"风险太高，请改用更安全的方式"}' \
  > sessions/{id}/signals/approval-high_risk_code-response.json
```

**审批门一览**：

| 门 ID | 触发条件 | 必须/可选 | 超时处理 |
|-------|---------|---------|---------|
| `research_direction` | 调研方向模糊 | 可选 | 自动继续（使用默认方向）|
| `high_risk_code` | 文件删除/系统命令/权限变更 | **必须** | **自动拒绝** |
| `publish_content` | 内容发布到外部平台 | 可选 | 自动继续（本地保存） |

---

## 模型选择速查

| 场景 | OpenAI | 国产 |
|------|--------|------|
| Supervisor/协调 | gpt-4o | qwen-plus / qwen-max |
| Researcher/搜索 | gpt-4o-mini | glm-4-plus |
| Writer/写作 | gpt-4o-mini | qwen-plus |
| Coder/编程 | gpt-4o / o4-mini | qwen-coder-plus |

---

## 文档导航

| 文档 | 内容 |
|------|------|
| [blackboard.md](blackboard.md) | 黑板机制（共享工作区） |
| [memory.md](memory.md) | 三层记忆架构 |
| [error-recovery.md](error-recovery.md) | 错误恢复策略 |
| [approval-gates.md](approval-gates.md) | 审批门机制 |
| [deployment.md](deployment.md) | 部署和框架接入 |
| [sessions.md](sessions.md) | 会话体系和上下文干预 |
| [streaming.md](streaming.md) | SSE 流式对接 |
| [skills.md](skills.md) | MCP Skills 加载指南 |
| [communication-protocol.md](communication-protocol.md) | Agent 间消息格式 |
| [best-practices.md](best-practices.md) | 最佳实践 |
| [troubleshooting.md](troubleshooting.md) | 故障排查 |
