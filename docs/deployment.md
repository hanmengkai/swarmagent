# 部署指南

## 前置要求

- **Node.js**: v20+（MCP skills 需要）
- **支持多 Agent 的 AI 框架**（见下方框架接入章节）
- **模型 API Key**（OpenAI / Anthropic / Azure / 国产兼容接口）

---

## 快速初始化

```bash
# 克隆或下载模板
cd /app/work
git clone <repo_url> swarmAgent
cd swarmAgent

# 运行初始化脚本
bash deploy.sh

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入 API Key 和模型配置
```

---

## 框架接入方式

本模板的 agent 行为定义在 Markdown 文件中，与框架无关。根据你的技术栈选择接入方式：

### 方式 A：自建 Node.js 网关（推荐）

读取 `config/swarm.json`，实现 agent 路由和 MCP skill 加载：

```bash
# 参考实现（假设你有 swarm-gateway 包）
npx swarm-gateway --config config/swarm.json --env .env
```

### 方式 B：LangGraph（Python）

```python
from langgraph.graph import StateGraph
from swarm_agent import SupervisorNode, ResearcherNode, WriterNode, CoderNode

graph = StateGraph(AgentState)
graph.add_node("supervisor", SupervisorNode("src/supervisor"))
graph.add_node("researcher", ResearcherNode("src/researcher"))
graph.add_node("writer", WriterNode("src/writer"))
graph.add_node("coder", CoderNode("src/coder"))
# 加载 SOUL.md 和 AGENTS.md 作为 system prompt
```

### 方式 C：CrewAI

```python
from crewai import Agent, Crew, Task

supervisor = Agent(
    role="蜂群协调者",
    backstory=open("src/supervisor/SOUL.md").read(),
    tools=[call_agent_tool, session_tool]
)
# 类似方式加载其他 agent
```

### 方式 D：Claude Code

将 SOUL.md 内容引入 CLAUDE.md，每个 agent 作为一个 Project：

```bash
# 在 supervisor workspace 下
cp src/supervisor/SOUL.md src/supervisor/CLAUDE.md
# Claude Code 会自动加载 CLAUDE.md 作为上下文
```

---

## MCP Skills 配置

Skills 在 `config/skills.json` 中定义，框架启动时加载。

### 验证 skill 可用性

```bash
# 测试 filesystem skill
npx -y @modelcontextprotocol/server-filesystem . --test

# 测试 fetch skill
npx -y @modelcontextprotocol/server-fetch --test

# 测试 brave-search skill（需要 API Key）
BRAVE_API_KEY=your_key npx -y @modelcontextprotocol/server-brave-search --test
```

### 添加自定义 skill

在 `config/skills.json` 的 `mcpServers` 中添加条目，参见 [docs/skills.md](skills.md)。

---

## 会话系统初始化

```bash
# sessions/ 目录由 deploy.sh 自动创建
# 运行时会自动生成 session 子目录

# 检查会话目录
ls sessions/
```

更多会话管理内容见 [docs/sessions.md](sessions.md)。

---

## 环境变量参考

| 变量 | 必须 | 默认值 | 说明 |
|------|------|--------|------|
| `MODEL_PROVIDER` | 是 | — | 模型提供商 |
| `OPENAI_API_KEY` | 视情况 | — | OpenAI API Key |
| `SUPERVISOR_MODEL` | 否 | `gpt-4o` | Supervisor 使用的模型 |
| `RESEARCHER_MODEL` | 否 | `gpt-4o-mini` | Researcher 使用的模型 |
| `WRITER_MODEL` | 否 | `gpt-4o-mini` | Writer 使用的模型 |
| `CODER_MODEL` | 否 | `gpt-4o` | Coder 使用的模型 |
| `BRAVE_API_KEY` | 否 | — | 网络搜索 skill |
| `GITHUB_TOKEN` | 否 | — | GitHub skill |
| `WORKSPACE_ROOT` | 否 | `.` | 工作空间根目录 |
| `TIMEZONE` | 否 | `Asia/Shanghai` | 时区 |

---

## 生产环境建议

### 权限最小化

```json
{
  "researcher": {
    "tools": {
      "allow": ["web_search", "fetch", "read"],
      "deny": ["exec", "write", "session_write"]
    }
  }
}
```

### 沙箱隔离

对于 researcher 和 writer（不需要执行代码的 agent），启用沙箱：

```json
{
  "sandbox": { "mode": "all", "scope": "agent" }
}
```

### 凭证管理

- 使用 `.env` 文件，不提交到 git
- 生产环境使用 Vault、Secret Manager 等工具
- 定期轮换 API Key

---

## 验证清单

- [ ] `node --version` 显示 v20+
- [ ] `.env` 已配置模型 API Key
- [ ] `config/swarm.json` 语法正确
- [ ] `sessions/` 目录已创建
- [ ] 发送测试请求并收到流式响应

---

*部署完成只是开始，持续观测和优化才能发挥最大价值*
