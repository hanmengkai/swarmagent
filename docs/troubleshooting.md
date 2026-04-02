# 故障排查手册

## 快速诊断流程

```
问题出现
   ↓
1. 检查配置语法   → node -e "JSON.parse(require('fs').readFileSync('config/swarm.json','utf8'))"
   ↓
2. 检查环境变量   → cat .env | grep -v "^#"
   ↓
3. 测试 skill    → npx -y @modelcontextprotocol/server-fetch --help
   ↓
4. 检查 sessions → ls sessions/
   ↓
5. 查看日志      → 查看框架的输出日志
```

---

## 常见问题与解决方案

### 1. Agent 无法相互通信

**症状**: call_agent 无响应，或报 "agent not found"

**检查**:
```json
// config/swarm.json
{
  "communication": {
    "agentToAgent": {
      "enabled": true,
      "allow": ["supervisor", "researcher", "writer", "coder"]
    }
  }
}
```

**验证**: 确认 agent id 拼写与 `agents.list` 中完全一致。

---

### 2. MCP Skill 启动失败

**症状**: `skill not found` 或 `npx: command not found`

**原因**:
- Node.js 版本过低（需 v20+）
- 网络问题导致 npx 下载失败
- API Key 未配置

**解决**:
```bash
# 验证 Node.js 版本
node --version   # 需要 v20+

# 手动测试 skill
npx -y @modelcontextprotocol/server-filesystem . --help

# 检查需要 API Key 的 skill
echo $BRAVE_API_KEY   # 不能为空
```

**预缓存**（网络不稳定时）:
```bash
PREFETCH_SKILLS=true bash deploy.sh
```

---

### 3. 流式响应中断

**症状**: SSE 连接断开，只收到部分 token

**检查**:
- 确认请求头包含 `Accept: text/event-stream`
- 确认 `config/swarm.json` 中 `stream.enabled: true`
- 检查反向代理（nginx/caddy）是否禁用了 buffering

**Nginx 配置**（必须加）:
```nginx
location /v1/stream {
    proxy_pass http://localhost:3000;
    proxy_buffering off;
    proxy_cache off;
    proxy_set_header Connection '';
    proxy_http_version 1.1;
    chunked_transfer_encoding on;
}
```

---

### 4. 会话上下文未生效

**症状**: 写入 `sessions/{id}/context.md` 后 agent 未使用新内容

**原因**:
- `contextInjection.enabled` 未开启
- `watchInterval` 设置太长（默认 1000ms）
- Agent 已完成当前轮次，新内容在下一轮才生效

**检查**:
```json
// config/swarm.json
{
  "sessions": {
    "contextInjection": {
      "enabled": true,
      "watchInterval": 1000
    }
  }
}
```

**验证文件写入**:
```bash
# 确认文件已保存
cat sessions/{id}/context.md

# 检查文件权限
ls -la sessions/{id}/
```

---

### 5. Agent 响应质量下降

**症状**: Agent 输出变得混乱、忘记角色、输出格式错乱

**原因**:
- 上下文过长（超过 50k tokens）
- SOUL.md / AGENTS.md 内容被截断
- 注入的 context.md 内容格式混乱

**解决**:
```json
// 开启 compaction
{
  "agents": {
    "defaults": {
      "compaction": {
        "mode": "safeguard",
        "threshold": 50000
      }
    }
  }
}
```

**检查 context.md 格式**:
- 确保注入内容有清晰的 `##` 标题分隔
- 避免注入过长的无结构文本

---

### 6. 会话历史过大导致性能下降

**症状**: agent 启动慢，内存占用高

**解决**:
```bash
# 归档超过 7 天的会话
find sessions/ -maxdepth 1 -type d -mtime +7 -exec mv {} sessions/archive/ \;

# 或清空历史（谨慎）
rm -rf sessions/*/history.jsonl
```

**预防**: 确认 `sessions.retention` 配置生效，框架应自动清理过期会话。

---

### 7. 模型 API 调用失败

**症状**: 400/401/429 错误

| 错误码 | 原因 | 解决 |
|--------|------|------|
| 401 | API Key 无效或过期 | 检查 `.env` 中的 Key |
| 429 | 速率限制 | 降低并发，或切换模型 |
| 400 | 请求格式错误 | 检查 model id 是否正确 |
| 503 | 服务不可用 | 稍后重试，或切换到备用模型 |

**检查 API Key**:
```bash
# 测试 OpenAI
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY" | jq '.data[0].id'
```

---

## 调试技巧

### 本地验证配置

```bash
# 验证 JSON 语法
node -e "JSON.parse(require('fs').readFileSync('config/swarm.json','utf8'))" \
  && echo "OK" || echo "语法错误"

node -e "JSON.parse(require('fs').readFileSync('config/skills.json','utf8'))" \
  && echo "OK" || echo "语法错误"
```

### 会话状态检查

```bash
# 查看所有活跃会话
ls -lt sessions/ | head -10

# 查看某个会话的元数据
cat sessions/{id}/meta.json

# 查看消息历史（最后 5 条）
tail -5 sessions/{id}/history.jsonl | jq .
```

### 手动测试流式响应

```bash
curl -N -X POST http://localhost:3000/v1/agents/supervisor/chat \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"session_id":"debug-001","message":"hi","stream":true}' \
  | head -20
```

---

## 收集诊断信息

提交 issue 时，请附上：

```bash
# 系统信息
node --version
cat config/swarm.json | jq '{version,agents:.agents.list|map(.id)}'

# 会话信息（脱敏）
ls sessions/
cat sessions/{id}/meta.json

# 错误日志（来自你的 Agent 框架）
```

---

*遇到问题不要慌，按流程一步步排查*
