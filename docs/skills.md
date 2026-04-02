# Skills 协议指南

## 概述

蜂群系统采用 **MCP（Model Context Protocol）** 作为 skills 标准协议。MCP 由 Anthropic 发起，已成为 AI agent 工具集成的开放标准，拥有大量开源实现。

使用 MCP 的优势：
- 直接加载 npm/PyPI 上数百个现成 MCP server
- 跨模型、跨框架兼容
- 每个 skill 有标准化的工具声明（JSON Schema）
- 支持本地进程、远程 HTTP 两种挂载方式

---

## 三种挂载方式

### 方式 1：npm 包（最常用）

```json
{
  "brave-search": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-brave-search"],
    "env": { "BRAVE_API_KEY": "${BRAVE_API_KEY}" }
  }
}
```

`npx -y` 会自动安装，无需手动 `npm install`。

### 方式 2：Python 包

```json
{
  "my-skill": {
    "command": "python",
    "args": ["-m", "my_skill_package"],
    "env": { "API_KEY": "${MY_API_KEY}" }
  }
}
```

或使用 `uvx`（推荐，无需 virtualenv）：

```json
{
  "mcp-server-sqlite": {
    "command": "uvx",
    "args": ["mcp-server-sqlite", "--db-path", "./data/swarm.db"]
  }
}
```

### 方式 3：远程 HTTP（Streamable HTTP）

```json
{
  "remote-skill": {
    "url": "https://your-server.com/mcp",
    "headers": { "Authorization": "Bearer ${REMOTE_SKILL_TOKEN}" }
  }
}
```

---

## 官方开源 Skills 列表

以下 skill 来自 [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers)，可直接加载：

### 信息获取类

| Skill 名称 | npm 包 | 说明 | 适合 agent |
|-----------|--------|------|-----------|
| `brave-search` | `@modelcontextprotocol/server-brave-search` | 网页搜索 | researcher |
| `fetch` | `@modelcontextprotocol/server-fetch` | URL 内容抓取 | researcher |
| `puppeteer` | `@modelcontextprotocol/server-puppeteer` | 浏览器自动化 | researcher |
| `youtube-transcript` | `mcp-youtube-transcript` | YouTube 字幕提取 | researcher |

### 文件与数据类

| Skill 名称 | npm 包 | 说明 | 适合 agent |
|-----------|--------|------|-----------|
| `filesystem` | `@modelcontextprotocol/server-filesystem` | 文件读写 | 所有 |
| `sqlite` | `@modelcontextprotocol/server-sqlite` | SQLite 操作 | coder |
| `postgres` | `@modelcontextprotocol/server-postgres` | PostgreSQL 操作 | coder |
| `redis` | `mcp-server-redis` | Redis 操作 | coder |

### 开发工具类

| Skill 名称 | npm 包 | 说明 | 适合 agent |
|-----------|--------|------|-----------|
| `github` | `@modelcontextprotocol/server-github` | GitHub API | coder |
| `gitlab` | `@modelcontextprotocol/server-gitlab` | GitLab API | coder |
| `git` | `mcp-server-git` | 本地 git 操作 | coder |
| `docker` | `mcp-server-docker` | Docker 容器管理 | coder |

### AI 增强类

| Skill 名称 | npm 包 | 说明 | 适合 agent |
|-----------|--------|------|-----------|
| `memory` | `@modelcontextprotocol/server-memory` | KV 持久化记忆 | 所有 |
| `sequential-thinking` | `@modelcontextprotocol/server-sequential-thinking` | 结构化推理 | supervisor |
| `everything` | `@modelcontextprotocol/server-everything` | 测试用全能 skill | 开发调试 |

---

## 配置示例（config/skills.json）

### 最小配置（推荐入门）

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "."]
    },
    "fetch": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-fetch"]
    },
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    }
  }
}
```

### 完整配置

参见 [config/skills.json](../config/skills.json)。

---

## Agent 专属 Skills

全局 skills 所有 agent 共享；如需某个 agent 独享，在其 workspace 下创建 skills 目录：

```
src/
├── researcher/
│   └── skills/                 # researcher 专属
│       └── mcp-config.json     # 同 skills.json 格式，仅对此 agent 生效
├── coder/
│   └── skills/
│       └── mcp-config.json
```

权限隔离建议：
- researcher：只加载 `fetch`, `brave-search`, `puppeteer`
- writer：只加载 `filesystem`, `fetch`
- coder：加载 `filesystem`, `github`, `sqlite`, `docker`

---

## 开发自定义 Skill

如果开源 skill 不满足需求，可自行开发。MCP server 的最简实现：

### TypeScript 示例

```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "my-custom-skill", version: "1.0.0" });

server.tool(
  "translate_text",
  "将文本翻译为目标语言",
  {
    text: z.string().describe("待翻译文本"),
    target_lang: z.string().describe("目标语言代码，如 en, zh, ja"),
  },
  async ({ text, target_lang }) => {
    // 实现翻译逻辑
    const result = await callTranslationAPI(text, target_lang);
    return { content: [{ type: "text", text: result }] };
  }
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

然后在 skills.json 中注册：

```json
{
  "my-custom-skill": {
    "command": "node",
    "args": ["./skills/my-custom-skill/index.js"]
  }
}
```

### Python 示例

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my-custom-skill")

@mcp.tool()
def translate_text(text: str, target_lang: str) -> str:
    """将文本翻译为目标语言"""
    return call_translation_api(text, target_lang)

if __name__ == "__main__":
    mcp.run()
```

---

## Skills 在 AGENTS.md 中的引用

不需要在 AGENTS.md 中显式加载 skill，只需按工具名调用即可。框架会自动将 MCP skill 注册为可用工具：

```markdown
## 工具使用

- **web_search** (来自 brave-search skill)：搜索最新信息
- **fetch** (来自 fetch skill)：抓取指定 URL 内容
- **memory_read/memory_write** (来自 memory skill)：读写持久化记忆
```

---

## 环境变量管理

所有 skill 的敏感配置通过环境变量注入，不写入配置文件：

```bash
# .env 文件（不提交到 git）
BRAVE_API_KEY=your_key_here
GITHUB_TOKEN=ghp_xxxx
MODEL_PROVIDER=openai
SUPERVISOR_MODEL=gpt-4o
RESEARCHER_MODEL=gpt-4o-mini
CODER_MODEL=gpt-4o
```

加载方式：

```bash
# 方式 1：直接 source
source .env && node swarm-gateway.js

# 方式 2：使用 dotenv
npx dotenv-cli -e .env -- node swarm-gateway.js
```

---

*MCP 是 AI 工具集成的未来标准 — 一次学习，处处可用*
