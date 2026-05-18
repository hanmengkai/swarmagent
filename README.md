# SwarmAgent — Multi-Agent Collaboration Template

**English** | [中文](README_CN.md)

[![GitHub](https://img.shields.io/badge/GitHub-hanmengkai%2Fswarmagent-181717?logo=github)](https://github.com/hanmengkai/swarmagent)
[![Gitee](https://img.shields.io/badge/Gitee-hmk__855__admin%2Fswarmagent-C71D23?logo=gitee)](https://gitee.com/hmk_855_admin/swarmagent)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Version](https://img.shields.io/badge/version-2.1.0-blue.svg)
![Platform Agnostic](https://img.shields.io/badge/platform-agnostic-green.svg)

> **Platform-agnostic multi-agent collaboration template**  
> Build AI agent teams for any domain using a Supervisor + Specialist layered architecture  
> No framework lock-in · MCP Skills plug-and-play · SSE streaming · Shared blackboard workspace

---

## Why SwarmAgent?

Most agent frameworks (MetaGPT, AutoGen, CrewAI) come with fixed roles and workflows, suited for specific use cases like automated coding.

SwarmAgent is a **template**, not a framework:

| Comparison | Fixed frameworks (MetaGPT etc.) | SwarmAgent |
|------------|--------------------------------|------------|
| Roles | Preset (PM/Architect/QA etc.) | Fully customizable |
| Workflow | Software company process | 4 modes to choose from |
| Platform dependency | The framework itself | None — plugs into any platform |
| Use cases | Automated coding | Any domain AI agent product |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Request                          │
└─────────────────────────────────────────────────────────────┘
                              │  SSE streaming response
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Supervisor Agent (coordinator / brain)          │
│  - Task understanding & decomposition                        │
│  - Intelligent routing & dispatch                            │
│  - Result aggregation & quality control                      │
│  - Session context management                                │
└─────────────────────────────────────────────────────────────┘
                              │  call_agent / spawn_agent
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Researcher   │    │ Writer       │    │ Coder        │
│ Research     │    │ Writing      │    │ Engineering  │
│ Specialist   │    │ Specialist   │    │ Specialist   │
└──────────────┘    └──────────────┘    └──────────────┘
        │                     │                     │
        └────────── Blackboard (shared workspace) + MCP Skills ───┘
```

### Core Features

| Feature | Description |
|---------|-------------|
| **Platform agnostic** | No framework lock-in; plugs into LangGraph, CrewAI, custom gateways, etc. |
| **Blackboard** | Shared workspace; outputs reused across agents to avoid duplicate work |
| **Three-tier memory** | Short-term (context window) / Working (session blackboard) / Long-term (MCP memory) |
| **MCP Skills** | Model Context Protocol compliant; load hundreds of open-source skills directly |
| **Error recovery** | Exponential backoff retries + checkpoint resume + graceful degradation |
| **Approval gates** | High-risk operations require human confirmation; cannot be bypassed |
| **Session system** | Every interaction bound to a `session_id`; supports context injection and history replay |
| **Streaming output** | SSE protocol; full streaming; agent switching is fully observable |

---

## Four Collaboration Modes

### 1. Supervisor Mode
- **Use case**: Tasks requiring a unified entry point and cross-domain collaboration
- **Characteristics**: Centralized coordination with quality control

### 2. Router Mode
- **Use case**: Different channels or user groups need different response styles
- **Characteristics**: Source-based auto-routing, stateless

### 3. Pipeline Mode
- **Use case**: Multi-step sequential processing
- **Characteristics**: Output becomes input, chained
- **Example**: Research → Write → Review → Format

### 4. Parallel Mode
- **Use case**: Tasks that can be split into independent subtasks
- **Characteristics**: Concurrent execution with result aggregation
- **Example**: Multi-competitor analysis, multi-angle code review

---

## Project Structure

```
swarmAgent/
├── config/
│   ├── swarm.json               # Main config (platform agnostic)
│   ├── swarm.schema.json        # JSON Schema (VS Code autocomplete)
│   └── skills.json              # MCP Skills registry
├── src/
│   ├── supervisor/              # Coordinator agent
│   │   ├── SOUL.md              # Role definition
│   │   ├── AGENTS.md            # Working guide (blackboard / memory / approval gates)
│   │   ├── USER.md              # Target user profile
│   │   ├── HEARTBEAT.md         # Heartbeat check config
│   │   ├── memory/              # Long-term memory
│   │   └── skills/              # Agent-specific skills
│   ├── researcher/              # Research specialist agent
│   ├── writer/                  # Writing specialist agent
│   ├── coder/                   # Engineering specialist agent
│   └── blogger/                 # Blog publishing agent
├── sessions/                    # Session data directory (generated at runtime)
│   ├── blackboard.template.json # Blackboard initialization template
│   └── {session_id}/
│       ├── blackboard.json      # Shared workspace (output storage)
│       ├── meta.json
│       ├── context.md           # Externally injected context
│       ├── history.jsonl
│       └── signals/             # Pause / resume / approval signals
├── examples/
│   ├── pipeline-example.md
│   ├── parallel-example.md
│   └── supervisor-example.md
├── docs/
│   ├── blackboard.md            # Blackboard mechanism
│   ├── memory.md                # Three-tier memory architecture
│   ├── error-recovery.md        # Error recovery strategies
│   ├── approval-gates.md        # Approval gate mechanism
│   ├── deployment.md            # Deployment guide
│   ├── sessions.md              # Session system
│   ├── streaming.md             # SSE streaming integration
│   ├── skills.md                # MCP Skills guide
│   ├── communication-protocol.md
│   ├── best-practices.md
│   ├── quick-reference.md
│   └── troubleshooting.md
├── variants/                    # Agent variant examples
│   ├── analyst.md
│   ├── reviewer.md
│   ├── translator.md
│   └── agent-creation-guide.md  # Complete guide for creating new agents
├── changelog/
│   ├── CHANGELOG.md
│   ├── VERIFICATION.md
│   ├── VERIFICATION_REPORT.md
│   └── OPTIMIZATION_SUMMARY.md
├── deploy.sh                    # Environment initialization script
├── .env.example                 # Environment variable template
├── requirements.txt
├── LICENSE
├── CONTRIBUTING.md
└── README.md
```

---

## Quick Start

> Full step-by-step instructions: [QUICKSTART.md](QUICKSTART.md)

### Step 1: Configure environment variables

```bash
cp .env.example .env
# Edit .env and fill in your model API key and other config
```

`.env.example` contents:

```bash
# Model provider (openai / anthropic / azure / ollama etc.)
MODEL_PROVIDER=openai
OPENAI_API_KEY=your_key_here

# Model for each agent
SUPERVISOR_MODEL=gpt-4o
RESEARCHER_MODEL=gpt-4o-mini
WRITER_MODEL=gpt-4o-mini
CODER_MODEL=gpt-4o

# Skills (optional)
BRAVE_API_KEY=your_brave_key
GITHUB_TOKEN=ghp_xxxx

# Workspace root
WORKSPACE_ROOT=/app/work
TIMEZONE=Asia/Shanghai
```

### Step 2: Install MCP Skills dependencies

```bash
# Verify Node.js v20+
node --version

# Install npx globally if not already available
npm install -g npx
```

MCP skills are installed automatically via `npx -y` on first use — no upfront `npm install` required.

### Step 3: Start the Gateway (choose your framework)

The agent configuration files (SOUL.md / AGENTS.md) are framework-agnostic. You can plug them into:

| Framework | How to integrate |
|-----------|----------------|
| Custom Node.js gateway | Read `config/swarm.json`, call model API |
| LangGraph | Map each agent to a Graph node |
| CrewAI | Map each agent to a CrewAI Agent |
| Droid | Load SOUL.md content as CLAUDE.md |

### Step 4: Verify

```bash
curl -N -X POST http://localhost:3000/v1/agents/supervisor/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"session_id":"test-001","message":"Hello","stream":true}'
```

---

## Model Recommendations

| Agent | OpenAI | Chinese providers | Reason |
|-------|--------|------------------|--------|
| Supervisor | gpt-4o | qwen-plus | Strong comprehension, good at coordination |
| Researcher | gpt-4o-mini | glm-4-plus | Information retrieval, cost-sensitive |
| Writer | gpt-4o-mini | qwen-plus | Text generation, stable quality |
| Coder | gpt-4o / o4-mini | qwen-coder-plus | Code-specific capability |
| Blogger | gpt-4o-mini | qwen-plus | Content rewriting, cost-sensitive |

---

## Documentation

### Core Mechanisms
- [Blackboard (blackboard.md)](docs/blackboard.md) — Shared workspace; outputs reused across agents
- [Memory layers (memory.md)](docs/memory.md) — Short-term / Working / Long-term three-tier architecture
- [Error recovery (error-recovery.md)](docs/error-recovery.md) — Retries, checkpoints, graceful degradation
- [Approval gates (approval-gates.md)](docs/approval-gates.md) — Human confirmation for high-risk operations

### Integration & Deployment
- [Session system (sessions.md)](docs/sessions.md) — session_id tracking and context injection
- [Streaming (streaming.md)](docs/streaming.md) — SSE protocol integration guide
- [MCP Skills (skills.md)](docs/skills.md) — Complete guide for loading open-source skills
- [Communication protocol (communication-protocol.md)](docs/communication-protocol.md) — Inter-agent message format

### Reference
- [Best practices (best-practices.md)](docs/best-practices.md)
- [Quick reference (quick-reference.md)](docs/quick-reference.md)
- [Troubleshooting (troubleshooting.md)](docs/troubleshooting.md)
- [Creating a new agent (agent-creation-guide.md)](variants/agent-creation-guide.md)

### Changelog
- [CHANGELOG.md](changelog/CHANGELOG.md)

---

## Best Practices

1. **Incremental expansion** — start with a single agent; split only when you hit a bottleneck
2. **Clear boundaries** — each agent owns exactly one domain
3. **Structured output** — each agent delivers a standard JSON Schema to reduce downstream misinterpretation
4. **Blackboard first** — don't regenerate what's already in the session blackboard
5. **Least privilege** — each agent only gets the skills it needs to complete its task
6. **Session isolation** — use a separate `session_id` per user or task
7. **Stream long tasks** — push progress via streaming for long-running tasks; avoid timeouts
8. **Gate high-risk ops** — irreversible operations must be human-confirmed before execution

---

## FAQ

**Q: What framework does this template depend on?**  
A: None. Agent behavior is defined in Markdown files and can be plugged into any framework that supports multi-agent collaboration.

**Q: How do I use Chinese LLM providers?**  
A: Update `MODEL_PROVIDER` and the corresponding API key in `.env`. Most Chinese models (Qwen, GLM, etc.) are OpenAI API compatible.

**Q: Do MCP skills need to be installed manually?**  
A: No. The config uses `npx -y` which auto-installs on first call.

**Q: Where is session data stored?**  
A: In `./sessions/` by default. You can switch to Redis or SQLite via `config/swarm.json`.

**Q: How do I create a new agent?**  
A: See [variants/agent-creation-guide.md](variants/agent-creation-guide.md). Copy the template directory, fill in SOUL.md / AGENTS.md, then register it in `config/swarm.json`.

---

## Contributing

PRs and issues welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## License

[MIT](LICENSE) © 2026 SwarmAgent Contributors

---

*Platform agnostic. Ready to use. Plugs into your AI infrastructure.*
