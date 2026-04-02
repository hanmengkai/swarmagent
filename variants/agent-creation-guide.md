# Agent 创建速查表

## 从现有模板创建新 Agent

### 步骤 1: 选择基础模板

| 目标角色 | 基础模板 | 修改重点 |
|---------|---------|---------|
| 翻译专家 | writer | 语言能力、翻译原则 |
| 数据分析师 | researcher | 分析方法、数据洞察 |
| 质量审核员 | coder | 审核标准、检查清单 |
| 日程管理 | supervisor | 时间管理、调度逻辑 |

### 步骤 2: 复制目录

```bash
# 复制基础模板目录
cp -r /app/work/swarmAgent/src/<基础> /app/work/swarmAgent/src/<新ID>
```

### 步骤 3: 修改文件

**必须修改**:
- `SOUL.md` - 角色定位、核心能力、工作流程
- `USER.md` - 服务对象、偏好设置

**可选修改**:
- `AGENTS.md` - 工作流程调整
- `HEARTBEAT.md` - 心跳检查项

### 步骤 4: 注册 Agent

编辑 `config/openclaw.json`，添加：

```json
{
  "id": "<新ID>",
  "name": "<显示名称>",
  "workspace": "/app/work/swarmAgent/src/<新ID>",
  "agentDir": "~/.openclaw/agents/<新ID>/agent",
  "model": "<推荐模型>",
  "identity": {
    "name": "<简称>",
    "emoji": "<emoji>"
  },
  "tools": {
    "allow": ["<工具列表>"],
    "deny": ["<禁止工具>"]
  }
}
```

### 步骤 5: 更新协作配置

在 `tools.agentToAgent.allow` 中添加新 Agent ID：

```json
"tools": {
  "agentToAgent": {
    "enabled": true,
    "allow": ["supervisor", "researcher", "writer", "coder", "<新ID>"]
  }
}
```

## 工具权限速查

| Agent 类型 | 推荐权限 | 禁止权限 |
|-----------|---------|---------|
| 研究类 | read, web_search, web_fetch | exec, edit |
| 写作类 | read, write, edit | exec, browser |
| 编码类 | read, write, edit, exec | browser |
| 审核类 | read | write, edit, exec |
| 协调类 | 全部允许 | 按需限制 |

## 模型选择速查

| 任务特点 | 推荐模型 |
|---------|---------|
| 通用/协调 | qwen3.5-plus |
| 中文/调研 | glm-4.7 |
| 代码实现 | qwen3-coder-plus |
| 快速响应 | glm-4.7 |
| 深度思考 | qwen3-max |

## Emoji 建议表

| 角色 | Emoji |
|-----|-------|
| 协调者 | 🎯 |
| 研究员 | 🔍 |
| 创作者 | ✍️ |
| 工程师 | ⚡ |
| 翻译 | 🌐 |
| 分析师 | 📊 |
| 审核员 | ✅ |
| 助手 | 🤖 |

---

*快速创建，快速迭代*