# SwarmAgent 蜂群模板方案

## 架构概述

本模板基于 OpenClaw 2026.2+ 最新多 Agent 架构，实现一个可扩展的蜂群协作系统。

### 核心设计理念

```
┌─────────────────────────────────────────────────────────────┐
│                      用户请求入口                            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Supervisor Agent (协调者/主脑)                   │
│  - 任务理解与分解                                            │
│  - 智能路由分发                                              │
│  - 结果聚合与质量把控                                        │
│  - 异常处理与容错                                            │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Specialist 1 │    │ Specialist 2 │    │ Specialist N │
│ (领域专家)    │    │ (领域专家)    │    │ (领域专家)    │
└──────────────┘    └──────────────┘    └──────────────┘
```

## 四种协作模式

### 1. Supervisor 模式（主管模式）
- **适用场景**: 需要统一入口、跨领域协作的任务
- **特点**: 中心化协调，顺序执行，有质量把控
- **示例**: 内容创作 pipeline（调研→写作→审核）

### 2. Router 模式（路由模式）
- **适用场景**: 不同渠道/用户群体需要不同风格响应
- **特点**: 基于来源自动路由，并行处理，无状态
- **示例**: 微信群用中文 agent，Telegram 群用英文 agent

### 3. Pipeline 模式（流水线模式）
- **适用场景**: 多步骤顺序处理的任务
- **特点**: 输出即输入，链式传递
- **示例**: 研究→草稿→审核→格式化

### 4. Parallel 模式（并行模式）
- **适用场景**: 任务可拆分为独立子任务
- **特点**: 同时执行，结果聚合
- **示例**: 多竞品分析、多角度代码审查

## 目录结构

```
/app/work/swarmAgent/
├── README.md                    # 本说明文档
├── deploy.sh                    # 一键部署脚本
├── config/
│   └── openclaw.json            # 主配置文件模板
├── src/
│   ├── supervisor/              # 协调者 agent
│   │   ├── SOUL.md
│   │   ├── AGENTS.md
│   │   ├── USER.md
│   │   └── HEARTBEAT.md
│   ├── researcher/              # 研究员 agent
│   │   ├── SOUL.md
│   │   ├── AGENTS.md
│   │   ├── USER.md
│   │   └── HEARTBEAT.md
│   ├── writer/                  # 写作者 agent
│   │   ├── SOUL.md
│   │   ├── AGENTS.md
│   │   ├── USER.md
│   │   └── HEARTBEAT.md
│   └── coder/                   # 程序员 agent
│       ├── SOUL.md
│       ├── AGENTS.md
│       ├── USER.md
│       └── HEARTBEAT.md
├── examples/
│   ├── pipeline-example.md      # Pipeline 协作示例
│   ├── parallel-example.md      # Parallel 协作示例
│   └── supervisor-example.md    # Supervisor 协作示例
└── docs/
    ├── deployment.md            # 部署指南
    ├── troubleshooting.md       # 故障排查
    ├── best-practices.md        # 最佳实践
    └── communication-protocol.md # 通信协议模板
```

## 快速开始

### 方式 A: 一键部署（推荐）

```bash
# 进入工作目录
cd /app/work/swarmAgent

# 运行部署脚本
bash deploy.sh

# 按提示配置 API Key
# 编辑 ~/.openclaw/agents/main/agent/auth-profiles.json

# 重启 Gateway
openclaw gateway restart
```

### 方式 B: 手动部署

#### 步骤 1: 创建 Agent 工作空间

```bash
# 创建协调者 agent
openclaw agents add supervisor \
  --model modelstudio/qwen3.5-plus \
  --workspace /app/work/swarmAgent/src/supervisor

# 创建研究员 agent
openclaw agents add researcher \
  --model modelstudio/glm-4.7 \
  --workspace /app/work/swarmAgent/src/researcher

# 创建写作者 agent
openclaw agents add writer \
  --model modelstudio/qwen3.5-plus \
  --workspace /app/work/swarmAgent/src/writer

# 创建程序员 agent
openclaw agents add coder \
  --model modelstudio/qwen3-coder-plus \
  --workspace /app/work/swarmAgent/src/coder
```

#### 步骤 2: 配置路由绑定

编辑 `~/.openclaw/openclaw.json`，添加或更新以下配置：

```json
{
  "agents": {
    "list": [
      {
        "id": "supervisor",
        "default": true,
        "workspace": "/app/work/swarmAgent/src/supervisor",
        "model": "modelstudio/qwen3.5-plus"
      },
      {
        "id": "researcher",
        "workspace": "/app/work/swarmAgent/src/researcher",
        "model": "modelstudio/glm-4.7"
      },
      {
        "id": "writer",
        "workspace": "/app/work/swarmAgent/src/writer",
        "model": "modelstudio/qwen3.5-plus"
      },
      {
        "id": "coder",
        "workspace": "/app/work/swarmAgent/src/coder",
        "model": "modelstudio/qwen3-coder-plus"
      }
    ]
  },
  "bindings": [
    {
      "agentId": "supervisor",
      "match": { "channel": "webchat" }
    }
  ],
  "tools": {
    "agentToAgent": {
      "enabled": true,
      "allow": ["supervisor", "researcher", "writer", "coder"]
    }
  }
}
```

#### 步骤 3: 配置模型凭证

编辑 `~/.openclaw/agents/main/agent/auth-profiles.json`:

```json
{
  "profiles": [
    {
      "name": "default",
      "provider": "modelstudio",
      "apiKey": "YOUR_MODELSTUDIO_API_KEY"
    }
  ]
}
```

#### 步骤 4: 重启网关并验证

```bash
openclaw gateway restart
openclaw agents list --bindings
```

## 配置详解

### 模型选择建议

| Agent 类型 | 推荐模型 | 理由 |
|-----------|---------|------|
| Supervisor | qwen3.5-plus | 平衡理解力与成本，适合协调任务 |
| Researcher | glm-4.7 | 中文信息检索与整理能力强 |
| Writer | qwen3.5-plus | 稳定输出，逻辑清晰 |
| Coder | qwen3-coder-plus | 专业代码理解与生成 |

### 沙箱与权限配置

```json
{
  "agents": {
    "list": [
      {
        "id": "writer",
        "sandbox": { "mode": "all", "scope": "agent" },
        "tools": {
          "allow": ["read", "browser", "web_search"],
          "deny": ["exec", "write"]
        }
      },
      {
        "id": "coder",
        "tools": {
          "allow": ["exec", "read", "write", "edit"],
          "deny": ["browser"]
        }
      }
    ]
  }
}
```

## 技能共享机制

```
~/.openclaw/skills/              # 全局共享技能
├── web-search/                  # 所有 agent 可用
├── file-tools/                  # 所有 agent 可用
└── image-gen/                   # 所有 agent 可用

/app/work/swarmAgent/src/writer/skills/  # 写作者专属技能
├── seo-checker/
└── article-template/

/app/work/swarmAgent/src/coder/skills/   # 程序员专属技能
├── code-review/
└── test-runner/
```

## 监控与调试

### 心跳检查

为每个 agent 配置 `HEARTBEAT.md`，定期检查在线状态。

### 日志级别

开发阶段启用详细日志，观察 agent 间通信：

```bash
openclaw gateway logs --level debug --follow
```

### 容错机制

在 Supervisor 的 AGENTS.md 中定义：
- 当 specialist agent 无响应时的 fallback 策略
- 超时重试机制
- 用户通知规则

## 最佳实践

1. **渐进式扩展**: 从单 agent 开始，遇到瓶颈再拆分
2. **明确边界**: 每个 agent 只负责一个领域，避免职责重叠
3. **结构化通信**: agent 间传递 JSON 格式数据，减少理解偏差
4. **最小权限**: 只授予 agent 完成任务所需的最小工具权限
5. **成本优化**: 简单任务由轻量模型处理，复杂任务用强力模型

## 常见问题

**Q: agent 数量越多越好吗？**
A: 否。个人使用 3-5 个足够，过多会增加通信开销和管理成本。

**Q: 如何减少 agent 间通信的 token 消耗？**
A: 
- Supervisor 先评估任务复杂度，简单任务自己处理
- 使用结构化数据传递，减少冗余上下文
- 为子 agent 分配轻量模型

**Q: agent 间出现理解偏差怎么办？**
A: 
- 使用标准化指令模板
- 在关键节点添加验证步骤
- 传递结构化 JSON 而非自由文本

## 下一步

1. 阅读 `examples/` 目录下的协作示例
2. 参考 `docs/deployment.md` 进行部署
3. 根据实际需求调整 agent 配置

---

*基于 OpenClaw 2026.2+ 多 Agent 架构设计*
*最后更新：2026-04-02*
