# SwarmAgent — A Runnable Multi-Agent Template

**English** | [中文](README_CN.md)

[![GitHub](https://img.shields.io/badge/GitHub-hanmengkai%2Fswarmagent-181717?logo=github)](https://github.com/hanmengkai/swarmagent)
[![Gitee](https://img.shields.io/badge/Gitee-hmk__855__admin%2Fswarmagent-C71D23?logo=gitee)](https://gitee.com/hmk_855_admin/swarmagent)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Version](https://img.shields.io/badge/version-2.3.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)

SwarmAgent is a small, readable Python template showing how to combine a supervisor, specialist agents, OpenAI-compatible models, MCP tools, SSE, file-backed sessions, and a shared blackboard into one runnable service.

It is intended for learning, prototyping, and customization. It does not claim to replace LangGraph, AutoGen, or the OpenAI Agents SDK, and it is not presented as production-ready without further hardening.

## Why SwarmAgent

- A compact Python runtime that is practical to read and modify.
- OpenAI-compatible API support for OpenAI, Qwen, DeepSeek, and compatible providers.
- Bundled web UI, SSE events, and file sessions for immediate local debugging.
- Markdown-defined agent identities through `SOUL.md`, `AGENTS.md`, and `USER.md`.
- Standards-compliant MCP lifecycle through the official Python SDK.

## Current Capability Matrix

| Capability | Status | Boundary |
|---|---|---|
| Supervisor delegation | ✅ | Synchronous `call_agent` delegation |
| Sequential pipelines | ✅ | Tool results and blackboard artifacts feed downstream agents |
| Parallel tasks | ✅ | Multiple `spawn_agent` calls from one model turn run concurrently and are joined |
| SSE streaming | ✅ | Tokens, switches, tools, errors, and completion events |
| File sessions | ✅ | UUID sessions, history, context intervention, pause/resume signals |
| Shared blackboard | ✅ | Session-scoped artifacts injected into subscribed agents |
| MCP stdio | ✅ | Official `mcp` SDK with initialize, discovery, and tool calls |
| API key | ✅ | `SWARM_API_KEY` protects `/v1/*` when configured |
| Redis/SQLite sessions | ❌ | Reserved in schema; runtime not implemented |
| Dedicated router engine | ❌ | Routing is currently decided by the supervisor model |
| Distributed task queue | ❌ | Parallel work runs in one process/event loop |
| Shell sandbox | ❌ | No shell execution tool is registered by default |

## Architecture

```text
User / Web UI
      │ HTTP + SSE
      ▼
Supervisor Agent
      ├── call_agent ─────► Specialist (sequential)
      ├── spawn_agent ────► Specialists (parallel within one turn)
      │
      ├── Session history / context / signals
      └── Blackboard artifacts
                           │
                           └── MCP tools (official SDK / stdio)
```

## Quick Start

Requirements: Python 3.11+. The default MCP configuration also requires Node.js 20+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Configure at least:

```bash
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-api-key
SUPERVISOR_MODEL=gpt-4o-mini
```

Open `http://localhost:8000`. See [QUICKSTART.md](QUICKSTART.md) for details.

## API Example

```bash
curl -N http://localhost:8000/v1/agents/default/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H "X-API-Key: $SWARM_API_KEY" \
  -d '{"message":"Research the topic, then produce an evidence-based brief."}'
```

Authentication is disabled for zero-config local development when `SWARM_API_KEY` is unset. Configure it whenever the service is reachable from an untrusted network. The web UI stores its key in browser session storage only.

## Parallel Semantics

Parallelism occurs when the supervisor emits multiple `spawn_agent` tool calls in the same model response. They execute concurrently and are joined before the next supervisor turn. This is not a durable background queue; tasks do not survive process termination.

## MCP Semantics

The runtime uses the official Python SDK to start a stdio server, initialize the connection, discover tools, call only a discovered tool, and close all resources. Default wrappers cover file reads, web fetches, and Brave search. Third-party MCP package and tool names can change, so real MCP smoke tests are recommended after dependency upgrades.

## Security Boundary

- Set `SWARM_API_KEY` and use HTTPS for any non-local deployment.
- External session identifiers are UUIDs and cannot be arbitrary filesystem paths.
- Required approvals fail closed on timeout.
- This template has no user database, tenant isolation, rate limiting, or distributed locking.
- Treat model and MCP output as untrusted data.

## Verification

```bash
pip install -r requirements-dev.txt
python tests/test_all.py
python -m pytest tests/test_mvp_contracts.py -q
python -m compileall -q app main.py
```

The MVP contract suite verifies real parallel timing, the MCP SDK lifecycle, fail-closed approvals, API-key protection, UUID session boundaries, and a deterministic `researcher → writer → supervisor` workflow.

## Documentation

- [Quick start](QUICKSTART.md)
- [Communication protocol](docs/communication-protocol.md)
- [Blackboard](docs/blackboard.md)
- [Sessions](docs/sessions.md)
- [SSE streaming](docs/streaming.md)
- [MCP skills](docs/skills.md)
- [Contributing](CONTRIBUTING.md)

## Roadmap

1. MCP connection pooling and live-server integration tests.
2. Queryable, cancellable, and resumable parallel jobs.
3. Redis/SQLite session backends.
4. OpenTelemetry traces and cost accounting.
5. User/tenant isolation and rate limiting.

## License

[MIT](LICENSE) © 2026 SwarmAgent Contributors
