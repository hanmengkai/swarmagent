# 部署指南

## 前置要求

### 系统要求

- **操作系统**: Linux/macOS/Windows (WSL2)
- **Node.js**: v20+
- **内存**: 建议 4GB+
- **存储**: 建议 10GB+ 可用空间

### OpenClaw 要求

- **版本**: 2026.2+ (支持完整多 Agent 功能)
- **Gateway**: 已安装并配置

## 快速部署

### 步骤 1: 安装 OpenClaw

```bash
# 使用 npm 全局安装
npm install -g openclaw

# 验证安装
openclaw --version
```

### 步骤 2: 创建 Agent 工作空间

```bash
# 进入工作目录
cd /app/work/swarmAgent

# 创建 Supervisor Agent
openclaw agents add supervisor \
  --model modelstudio/qwen3.5-plus \
  --workspace /app/work/swarmAgent/src/supervisor

# 创建 Researcher Agent
openclaw agents add researcher \
  --model modelstudio/glm-4.7 \
  --workspace /app/work/swarmAgent/src/researcher

# 创建 Writer Agent
openclaw agents add writer \
  --model modelstudio/qwen3.5-plus \
  --workspace /app/work/swarmAgent/src/writer

# 创建 Coder Agent
openclaw agents add coder \
  --model modelstudio/qwen3-coder-plus \
  --workspace /app/work/swarmAgent/src/coder
```

### 步骤 3: 配置模型凭证

编辑 `~/.openclaw/agents/<agentId>/agent/auth-profiles.json`:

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

### 步骤 4: 复制配置文件

```bash
# 将配置复制到 OpenClaw 配置目录
cp /app/work/swarmAgent/config/openclaw.json ~/.openclaw/openclaw.json

# 或者编辑现有配置，添加 agents 和 bindings 配置
```

### 步骤 5: 启用 Agent 间通信

确保配置中包含：

```json
{
  "tools": {
    "agentToAgent": {
      "enabled": true,
      "allow": ["supervisor", "researcher", "writer", "coder"]
    }
  }
}
```

### 步骤 6: 启动 Gateway

```bash
# 启动 OpenClaw Gateway
openclaw gateway start

# 查看状态
openclaw gateway status

# 查看日志
openclaw gateway logs --follow
```

### 步骤 7: 验证部署

```bash
# 列出所有 Agent
openclaw agents list

# 列出绑定关系
openclaw agents list --bindings

# 测试连接
openclaw channels status --probe
```

## 配置详解

### agents.list 配置

```json
{
  "id": "supervisor",           // Agent 唯一标识
  "name": "蜂群协调者",          // 显示名称
  "default": true,              // 是否为默认 Agent
  "workspace": "/path/to/ws",   // 工作空间路径
  "agentDir": "~/.openclaw/agents/supervisor/agent",  // 状态目录
  "model": "modelstudio/qwen3.5-plus",  // 默认模型
  "identity": {
    "name": "协调者",
    "emoji": "🎯"
  },
  "sandbox": {
    "mode": "all",              // 沙箱模式
    "scope": "agent"            // 每个 Agent 独立容器
  },
  "tools": {
    "allow": ["read", "write"], // 允许的工具
    "deny": ["exec"]            // 禁止的工具
  }
}
```

### bindings 配置

```json
{
  "bindings": [
    {
      "agentId": "supervisor",
      "match": {
        "channel": "webchat"    // 匹配 webchat 频道
      }
    },
    {
      "agentId": "researcher",
      "match": {
        "channel": "telegram",
        "peer": {
          "kind": "group",
          "id": "-1001234567890"  // 特定群组
        }
      }
    }
  ]
}
```

### 路由优先级

1. **peer 精确匹配** (最高优先级)
2. **parentPeer 匹配** (线程继承)
3. **guildId + roles** (Discord)
4. **guildId** (Discord 服务器)
5. **teamId** (Slack)
6. **accountId 匹配**
7. **channel 匹配**
8. **默认 Agent** (最低优先级)

## 频道配置

### WebChat (默认)

无需额外配置，启动 Gateway 即可使用。

### Telegram

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "accounts": {
        "default": {
          "botToken": "YOUR_TELEGRAM_BOT_TOKEN"
        }
      }
    }
  }
}
```

### Discord

```json
{
  "channels": {
    "discord": {
      "enabled": true,
      "accounts": {
        "default": {
          "token": "YOUR_DISCORD_BOT_TOKEN",
          "guilds": {
            "YOUR_GUILD_ID": {
              "channels": {
                "YOUR_CHANNEL_ID": {
                  "allow": true,
                  "requireMention": false
                }
              }
            }
          }
        }
      }
    }
  }
}
```

### WhatsApp

```bash
# 先登录
openclaw channels login --channel whatsapp --account default

# 扫码配对
```

## 沙箱配置

### 沙箱模式

| 模式 | 说明 | 适用场景 |
|-----|------|---------|
| `off` | 不启用沙箱 | 可信 Agent，需要完整系统访问 |
| `all` | 所有命令都沙箱化 | 不信任的 Agent 或生产环境 |
| `exec` | 仅 exec 命令沙箱化 | 平衡安全性和性能 |

### 沙箱范围

| 范围 | 说明 |
|-----|------|
| `agent` | 每个 Agent 独立容器 |
| `shared` | 所有 Agent 共享容器 |

### 示例配置

```json
{
  "sandbox": {
    "mode": "all",
    "scope": "agent",
    "docker": {
      "setupCommand": "apt-get update && apt-get install -y git curl"
    }
  }
}
```

## 技能配置

### 全局技能

位置：`~/.openclaw/skills/`

所有 Agent 共享的技能。

### Agent 专属技能

位置：`<workspace>/skills/`

仅该 Agent 可用。

### 技能优先级

1. Agent 专属技能 (优先)
2. 全局技能 (后备)

## 监控与调试

### 查看日志

```bash
# 实时日志
openclaw gateway logs --follow

# 指定级别
openclaw gateway logs --level debug

# 指定 Agent
openclaw gateway logs --agent supervisor
```

### 查看会话

```bash
# 列出会话
openclaw sessions list

# 查看会话历史
openclaw sessions history <session-key>
```

### 查看 Agent 状态

```bash
# 列出所有 Agent
openclaw agents list

# 查看详细信息
openclaw agents show supervisor
```

## 常见问题

### Q1: Gateway 启动失败

**检查**:
- 端口是否被占用
- 配置文件语法是否正确
- 模型凭证是否配置

```bash
# 检查端口
netstat -tlnp | grep 8080

# 验证配置
openclaw config validate
```

### Q2: Agent 无法通信

**检查**:
- `agentToAgent` 是否启用
- allow 列表是否包含相关 Agent
- Agent 是否正常运行

### Q3: 路由不生效

**检查**:
- bindings 配置顺序 (优先级从高到低)
- match 条件是否正确
- 频道是否已登录

### Q4: 沙箱命令执行失败

**检查**:
- Docker 是否运行
- 沙箱配置是否正确
- 命令是否在白名单中

## 性能优化

### 模型选择

- **轻量任务**: 使用 glm-4.7 等轻量模型
- **复杂任务**: 使用 qwen3.5-plus 等强力模型
- **代码任务**: 使用 qwen3-coder-plus 等专业模型

### 会话管理

- 定期清理过期会话
- 使用会话归档功能
- 避免单个会话过大

### 缓存策略

- 常用信息缓存到 memory/
- 避免重复搜索相同内容
- 使用结构化数据存储

## 安全建议

### 权限最小化

- 只授予必要的工具权限
- 敏感操作需要 Supervisor 批准
- 生产环境启用沙箱

### 凭证管理

- 使用环境变量存储敏感信息
- 不要将凭证提交到版本控制
- 定期轮换 API 密钥

### 审计日志

- 启用详细日志记录
- 定期审查 Agent 行为
- 监控异常活动

## 下一步

1. 阅读 `examples/` 目录了解协作模式
2. 根据实际需求调整配置
3. 开始使用蜂群系统处理任务

## 验证清单

部署完成后，逐项检查：

- [ ] Gateway 正常运行：`openclaw gateway status`
- [ ] 所有 Agent 已创建：`openclaw agents list`
- [ ] 路由绑定正确：`openclaw agents list --bindings`
- [ ] Agent 间通信已启用：检查配置
- [ ] 模型凭证已配置：检查 auth-profiles.json
- [ ] 频道已登录（如使用）：`openclaw channels status`

---

*部署完成只是开始，持续优化才能发挥最大价值*
