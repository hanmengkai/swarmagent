# 快速参考卡片

## 命令速查

### 部署相关
```bash
# 一键部署
bash deploy.sh

# 创建 Agent
openclaw agents add <id> --model <model> --workspace <path>

# 列出 Agent
openclaw agents list
openclaw agents list --bindings

# 重启 Gateway
openclaw gateway restart
```

### 调试相关
```bash
# 查看日志
openclaw gateway logs --follow
openclaw gateway logs --level debug

# 验证配置
openclaw config validate
openclaw doctor --fix

# 查看会话
openclaw sessions list
openclaw sessions history <key>
```

### 频道相关
```bash
# 登录频道
openclaw channels login --channel <telegram|whatsapp|discord>

# 检查状态
openclaw channels status --probe
```

## 配置速查

### Agent 配置模板
```json
{
  "id": "supervisor",
  "default": true,
  "workspace": "/path/to/workspace",
  "model": "modelstudio/qwen3.5-plus",
  "identity": {
    "name": "协调者",
    "emoji": "🎯"
  },
  "tools": {
    "allow": ["read", "write", "sessions_send"],
    "deny": ["exec"]
  }
}
```

### 路由绑定模板
```json
{
  "bindings": [
    {
      "agentId": "supervisor",
      "match": { "channel": "webchat" }
    },
    {
      "agentId": "researcher",
      "match": {
        "channel": "telegram",
        "peer": { "kind": "group", "id": "-1001234567890" }
      }
    }
  ]
}
```

### Agent 间通信配置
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

## 模型选择

| 任务类型 | 推荐模型 | 特点 |
|---------|---------|------|
| 通用/协调 | qwen3.5-plus | 平衡性能和成本 |
| 中文/调研 | glm-4.7 | 中文能力强 |
| 代码 | qwen3-coder-plus | 专业代码能力 |
| 深度思考 | qwen3-max | 复杂问题处理 |
| 快速响应 | glm-4.7 | 轻量快速 |

## 协作模式

| 模式 | 适用场景 | 特点 |
|-----|---------|------|
| Supervisor | 统一入口 | 集中调度 |
| Router | 多渠道 | 自动路由 |
| Pipeline | 多步骤 | 顺序处理 |
| Parallel | 可拆分 | 并行执行 |

## 任务分发决策树

```
用户请求
  ↓
是否需要外部信息？
├─ 是 → @researcher
└─ 否 → 是否需要创作？
         ├─ 是 → @writer
         └─ 否 → 是否需要编程？
                  ├─ 是 → @coder
                  └─ 否 → Supervisor 自行处理
```

## 通信模板

### 给子 Agent 的指令
```markdown
## 任务
[清晰描述]

## 背景
[必要上下文]

## 要求
- [具体要求]

## 输出格式
[期望格式]
```

### 进度汇报
```markdown
## 进度汇报

**状态**: [进行中 | 已完成 | 受阻]
**完成度**: [0-100%]

### 已完成
- [工作项]

### 遇到的问题
[如有]

### 预计完成时间
[时间]
```

## 故障排查

| 问题 | 检查项 | 解决方案 |
|-----|-------|---------|
| Gateway 启动失败 | 端口占用 | `lsof -i :18789` |
| Agent 无法通信 | agentToAgent 配置 | 检查 enabled 和 allow |
| 路由不生效 | bindings 顺序 | 精确匹配在前 |
| 沙箱失败 | Docker 状态 | `docker ps` |
| 内存搜索不可用 | embedding provider | 配置 API Key 或禁用 |

## 文件位置

| 文件 | 路径 |
|-----|------|
| 主配置 | `~/.openclaw/openclaw.json` |
| Agent 凭证 | `~/.openclaw/agents/<id>/agent/auth-profiles.json` |
| 会话存储 | `~/.openclaw/agents/<id>/sessions/` |
| 全局技能 | `~/.openclaw/skills/` |
| 专属技能 | `<workspace>/skills/` |

## 常用链接

- 官方文档：https://docs.openclaw.ai
- GitHub: https://github.com/openclaw/openclaw
- 技能市场：https://clawhub.ai
- 社区：https://discord.com/invite/clawd

---

*打印此卡片放在手边，快速查阅*
