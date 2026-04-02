# 故障排查手册

## 快速诊断流程

```
问题出现
   ↓
1. 检查 Gateway 状态 → openclaw gateway status
   ↓
2. 查看日志 → openclaw gateway logs --follow
   ↓
3. 验证配置 → openclaw config validate
   ↓
4. 检查 Agent → openclaw agents list
   ↓
5. 测试连接 → openclaw channels status --probe
```

## 常见问题与解决方案

### 1. Gateway 启动失败

#### 症状
```bash
$ openclaw gateway start
Error: Port 18789 is already in use
```

#### 原因
- 端口被占用
- 配置文件语法错误
- 凭证配置缺失

#### 解决方案

**检查端口占用**:
```bash
# 查看占用端口的进程
lsof -i :18789
# 或
netstat -tlnp | grep 18789

# 杀死占用进程
kill -9 <PID>
```

**验证配置**:
```bash
openclaw config validate
# 或
openclaw doctor --fix
```

**检查凭证**:
```bash
# 查看 auth-profiles.json
cat ~/.openclaw/agents/main/agent/auth-profiles.json
```

---

### 2. Agent 无法通信

#### 症状
- sessions_send 失败
- Agent 间消息无法传递
- 错误提示 "agent not found" 或 "not allowed"

#### 原因
- agentToAgent 未启用
- allow 列表配置错误
- Agent ID 不匹配

#### 解决方案

**检查配置**:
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

**验证 Agent 存在**:
```bash
openclaw agents list
```

**检查会话**:
```bash
openclaw sessions list
```

---

### 3. 路由绑定不生效

#### 症状
- 消息发送到错误的 Agent
- bindings 配置后无效果
- 总是路由到默认 Agent

#### 原因
- bindings 顺序错误
- match 条件配置错误
- 频道未正确登录

#### 解决方案

**检查 bindings 顺序**（优先级从高到低）:
```json
{
  "bindings": [
    // 1. peer 精确匹配（最高优先级）
    {
      "agentId": "researcher",
      "match": {
        "channel": "telegram",
        "peer": { "kind": "group", "id": "-1001234567890" }
      }
    },
    // 2. channel 匹配
    {
      "agentId": "supervisor",
      "match": { "channel": "webchat" }
    },
    // 3. 默认（最低优先级）
    {
      "agentId": "supervisor",
      "match": {}
    }
  ]
}
```

**验证路由**:
```bash
openclaw agents list --bindings
```

---

### 4. 沙箱命令执行失败

#### 症状
```bash
Error: Command execution blocked by sandbox
```

#### 原因
- 沙箱模式配置过严
- Docker 未运行
- 命令不在允许列表

#### 解决方案

**检查沙箱配置**:
```json
{
  "sandbox": {
    "mode": "all",  // 或 "exec" 或 "off"
    "scope": "agent"
  }
}
```

**验证 Docker**:
```bash
docker ps
# 如果未运行
sudo systemctl start docker
```

**临时关闭沙箱（开发环境）**:
```json
{
  "sandbox": {
    "mode": "off"
  }
}
```

---

### 5. 内存搜索不可用

#### 症状
```
Memory search is enabled, but no embedding provider is ready.
```

#### 原因
- 缺少 embedding provider API key
- 记忆后端配置错误

#### 解决方案

**方案 1: 配置 embedding provider**
```json
{
  "auth": {
    "profiles": {
      "openai:default": {
        "provider": "openai",
        "apiKey": "sk-xxx"
      }
    }
  },
  "memory": {
    "backend": "qmd",
    "qmd": {
      "embeddingProvider": "openai"
    }
  }
}
```

**方案 2: 禁用内存搜索**
```json
{
  "agents": {
    "defaults": {
      "memorySearch": {
        "enabled": false
      }
    }
  }
}
```

---

### 6. Agent 响应缓慢

#### 症状
- 响应时间超过 30 秒
- token 消耗异常高
- 频繁超时

#### 原因
- 上下文过大
- 模型选择不当
- 网络延迟

#### 解决方案

**启用 compaction**:
```json
{
  "agents": {
    "list": [
      {
        "id": "supervisor",
        "compaction": {
          "mode": "auto",
          "threshold": 50000
        }
      }
    ]
  }
}
```

**优化模型选择**:
```json
{
  "agents": {
    "list": [
      {
        "id": "researcher",
        "model": "modelstudio/glm-4.7"  // 轻量模型用于简单任务
      }
    ]
  }
}
```

**清理会话历史**:
```bash
# 列出会话
openclaw sessions list

# 删除过期会话（谨慎操作）
rm ~/.openclaw/agents/<agentId>/sessions/<old-session>.jsonl
```

---

### 7. 技能无法使用

#### 症状
```
Skill not found: web-search
```

#### 原因
- 技能未安装
- 技能路径配置错误
- 技能被禁用

#### 解决方案

**检查技能状态**:
```bash
openclaw skills list
```

**安装技能**:
```bash
# 从 ClawHub 安装
openclaw skills install <skill-name>

# 或手动复制
cp -r /path/to/skill ~/.openclaw/skills/
```

**启用技能**:
```json
{
  "skills": {
    "entries": {
      "web-search": {
        "enabled": true
      }
    }
  }
}
```

---

### 8. 频道连接失败

#### 症状
- 无法接收消息
- 无法发送消息
- 认证失败

#### 原因
- 凭证过期
- 网络问题
- 频道配置错误

#### 解决方案

**重新登录频道**:
```bash
# Telegram
openclaw channels login --channel telegram

# WhatsApp
openclaw channels login --channel whatsapp

# Discord
openclaw channels login --channel discord
```

**检查频道状态**:
```bash
openclaw channels status --probe
```

**查看频道日志**:
```bash
openclaw gateway logs --grep "channel"
```

---

## 调试技巧

### 启用详细日志

```bash
# 设置日志级别
export OPENCLAW_LOG_LEVEL=debug

# 或直接查看
openclaw gateway logs --level debug --follow
```

### 测试 Agent 响应

```bash
# 发送测试消息
openclaw sessions send --agent supervisor --message "测试"

# 查看会话历史
openclaw sessions history <session-key>
```

### 性能分析

```bash
# 查看资源使用
top -p $(pgrep -f openclaw)

# 查看内存使用
ps aux | grep openclaw
```

---

## 紧急恢复

### Gateway 卡死

```bash
# 强制停止
openclaw gateway stop --force

# 清理锁文件
rm ~/.openclaw/agents/*/sessions/*.lock

# 重启
openclaw gateway start
```

### 配置损坏

```bash
# 备份当前配置
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.bak

# 使用默认配置
openclaw configure

# 或从模板恢复
cp /app/work/swarmAgent/config/openclaw.json ~/.openclaw/openclaw.json
```

### 会话数据丢失

```bash
# 从备份恢复
cp ~/.openclaw/agents/main/sessions/sessions.json.bak \
   ~/.openclaw/agents/main/sessions/sessions.json

# 或重建会话索引
openclaw sessions rebuild
```

---

## 获取帮助

### 官方资源
- 文档：https://docs.openclaw.ai
- GitHub: https://github.com/openclaw/openclaw
- Discord: https://discord.com/invite/clawd

### 本地帮助
```bash
openclaw help
openclaw <command> --help
```

### 收集诊断信息

```bash
# 生成诊断报告
openclaw doctor > diagnosis.txt

# 收集日志
openclaw gateway logs --since 1h > logs.txt

# 系统信息
uname -a > system.txt
node --version >> system.txt
openclaw --version >> system.txt
```

---

*遇到问题不要慌，按流程一步步排查*
