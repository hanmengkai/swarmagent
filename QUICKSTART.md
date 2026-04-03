# 快速启动指南

## 已完成的优化

### ✅ 高优先级
1. **Agent 间通信** - 实现了 `call_agent` 和 `spawn_agent` 工具
2. **MCP Skills 加载器** - 支持动态加载 MCP 服务器作为工具

### ✅ 中优先级
3. **会话系统增强** - 信号处理（pause/resume/inject）和上下文注入
4. **流式事件完整** - token/agent_switch/tool_call/tool_result/error/done

---

## 启动步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 API Key
```

必需配置：
```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-xxx
```

可选配置（MCP Skills）：
```bash
BRAVE_API_KEY=xxx        # 网络搜索
GITHUB_TOKEN=xxx         # GitHub 操作
WORKSPACE_ROOT=.         # 工作空间
```

### 3. 启动服务

```bash
python main.py
```

服务将在 `http://localhost:8000` 启动

### 4. 访问 Web UI

打开浏览器访问：`http://localhost:8000`

---

## API 端点

### 聊天接口
```bash
POST /v1/agents/default/chat
Content-Type: application/json

{
  "message": "帮我调研一下 2026 年 AI Agent 的发展趋势",
  "session_id": "optional-uuid"
}
```

返回 SSE 流式响应。

### 会话控制

```bash
# 暂停会话
POST /v1/sessions/{session_id}/pause

# 恢复会话
POST /v1/sessions/{session_id}/resume

# 注入消息
POST /v1/sessions/{session_id}/inject
Content-Type: application/json
{"message": "请关注中国市场"}

# 更新上下文
PUT /v1/sessions/{session_id}/context
Content-Type: application/json
{"message": "用户是技术决策者，关注成本和可行性"}
```

---

## 测试 Agent 协作

### 示例 1：调研 + 写作（Pipeline）

```
用户: 帮我写一篇关于多 Agent 架构的技术博客

流程:
1. Supervisor 收到请求
2. 委派 researcher 调研资料
3. 委派 writer 撰写文章
4. Supervisor 审核并返回
```

### 示例 2：并行任务（Parallel）

```
用户: 同时分析 OpenAI、Anthropic、Google 三家的 Agent 产品

流程:
1. Supervisor 收到请求
2. 并行启动 3 个 researcher 实例
3. 等待所有结果返回
4. Supervisor 聚合并对比
```

---

## 新增功能说明

### 1. Agent 通信工具

**call_agent** - 同步调用，等待结果
```json
{
  "agent_id": "researcher",
  "task": "调研 AI Agent 市场规模",
  "reason": "需要数据支撑"
}
```

**spawn_agent** - 异步调用，并行执行
```json
{
  "agent_id": "researcher",
  "task": "分析竞品 A",
  "timeout": 300
}
```

### 2. MCP Skills

已集成的 MCP 工具：
- `mcp_read_file` - 读取文件
- `mcp_fetch` - 抓取 URL
- `mcp_search` - 网络搜索（需要 BRAVE_API_KEY）

配置文件：`config/skills.json`

### 3. 会话控制

**暂停/恢复**：在长任务执行中暂停，修改上下文后恢复

**消息注入**：运行时向 agent 注入新指令

**上下文更新**：动态修改 `sessions/{id}/context.md`

### 4. 流式事件

前端可监听的事件类型：
- `token` - 文本流
- `agent_switch` - Agent 切换
- `tool_call` - 工具调用
- `tool_result` - 工具结果
- `error` - 错误信息
- `done` - 完成

---

## 故障排查

### MCP Skills 无法加载

检查 Node.js 版本：
```bash
node --version  # 需要 v20+
```

测试 MCP server：
```bash
npx -y @modelcontextprotocol/server-filesystem . --test
```

### Agent 无法通信

检查配置文件：
```bash
cat config/swarm.json | grep -A 5 "tools"
```

确保 `call_agent` 在 supervisor 的 `allow` 列表中。

### 会话信号不生效

检查 signals 目录：
```bash
ls -la sessions/{session_id}/signals/
```

手动创建暂停信号：
```bash
touch sessions/{session_id}/signals/pause
```

---

## 下一步建议

1. **添加更多 MCP Skills** - 参考 `config/skills.json` 添加 GitHub、SQLite 等
2. **自定义 Agent** - 参考 `variants/agent-creation-guide.md`
3. **生产部署** - 添加 Docker 支持和负载均衡
4. **监控告警** - 集成 Prometheus + Grafana

---

*现在你有一个功能完整的蜂群 Agent 系统了！*
