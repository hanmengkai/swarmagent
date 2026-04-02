# Pipeline 协作模式示例

## 场景：技术博客文章创作

### 任务描述

创作一篇关于"OpenClaw 多 Agent 架构"的技术博客文章。

### 协作流程

```
用户请求
   ↓
Supervisor (接收并分解任务)
   ↓
Researcher (调研资料)
   ↓
Writer (撰写文章)
   ↓
Coder (验证代码示例)
   ↓
Supervisor (最终审核)
   ↓
用户
```

## 详细步骤

### 步骤 1: Supervisor 接收任务

**用户输入**:
> 帮我写一篇关于 OpenClaw 多 Agent 架构的技术博客

**Supervisor 处理**:
```markdown
任务分析:
- 类型：技术文章创作
- 需要：资料调研 + 内容写作 + 代码验证
- 模式：Pipeline

执行计划:
1. @researcher 调研 OpenClaw 多 Agent 相关资料
2. @writer 根据调研结果撰写文章
3. @coder 验证文章中的代码示例
4. 我负责最终审核和输出
```

### 步骤 2: Researcher 调研

**Supervisor → Researcher**:
```markdown
## 任务
调研 OpenClaw 多 Agent 架构相关资料

## 要求
- 官方文档的核心概念
- 配置方法和最佳实践
- 实际应用场景
- 输出结构化报告
- 标注来源链接
```

**Researcher 输出**:
```markdown
# OpenClaw 多 Agent 调研报告

## 执行摘要
OpenClaw 2026.2+ 支持完整的多 Agent 协作系统，包括 Supervisor、Router、Pipeline、Parallel 四种模式。

## 核心概念

### 1. Agent 隔离
每个 Agent 有独立的：
- 工作空间 (workspace)
- 状态目录 (agentDir)
- 会话存储 (sessions)

### 2. 路由绑定 (Bindings)
消息路由优先级：
1. peer 精确匹配
2. parentPeer 匹配
3. guildId + roles
4. 默认 Agent

### 3. Agent 间通信
通过 sessions_send 工具实现，需配置：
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

## 来源
- [OpenClaw 官方文档 - Multi-Agent Routing](https://docs.openclaw.ai/concepts/multi-agent)
- [OpenClaw Multi-Agent Guide](https://www.heyuan110.com/posts/ai/2026-02-23-openclaw-multi-agent-guide/)
```

### 步骤 3: Writer 创作

**Supervisor → Writer**:
```markdown
## 任务
根据调研结果撰写技术博客文章

## 要求
- 标题吸引人
- 结构清晰（H2/H3组织）
- 包含代码示例
- 字数 2000-2500
- 适合技术读者
- 提供 SEO 元数据
```

**Writer 输出**:
```markdown
# 用 OpenClaw 打造你的 AI 特工队：多 Agent 架构实战

## 引言

你是否经历过这样的场景：让 AI 助手写篇文章，它却开始跟你讨论代码逻辑；让它查资料，它却纠结于格式细节...

问题不在于 AI 不够聪明，而在于你让它一个人干了整个团队的活。

今天，我们来聊聊如何用 OpenClaw 的多 Agent 架构，组建一支高效的 AI 特工队。

## 为什么需要多 Agent？

### 单 Agent 的三大瓶颈

1. **记忆膨胀**: 随着使用，记忆文件越积越多，响应变慢
2. **上下文污染**: 不同领域知识相互干扰
3. **成本失控**: 每次对话都携带无关背景，token 消耗激增

### 多 Agent 的核心哲学

让专业的人做专业的事：
- 研究员只负责搜集信息
- 写作者只负责内容创作
- 工程师只负责代码实现

## 架构设计

### 四层结构

```
┌─────────────────┐
│   Supervisor    │  ← 协调者
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│Research│ │Writer │  ← 专家 Agent
└───────┘ └───────┘
```

### 配置示例

```json
{
  "agents": {
    "list": [
      {
        "id": "supervisor",
        "model": "modelstudio/qwen3.5-plus",
        "workspace": "/path/to/supervisor"
      },
      {
        "id": "researcher",
        "model": "modelstudio/glm-4.7",
        "workspace": "/path/to/researcher"
      }
    ]
  },
  "tools": {
    "agentToAgent": {
      "enabled": true,
      "allow": ["supervisor", "researcher"]
    }
  }
}
```

## 实战：Pipeline 模式

### 场景：技术文章创作

1. **Researcher 调研**: 搜集资料、整理要点
2. **Writer 创作**: 根据资料撰写文章
3. **Coder 验证**: 检查代码示例
4. **Supervisor 审核**: 最终输出

### 关键代码

```bash
# 创建 Agent
openclaw agents add supervisor \
  --model modelstudio/qwen3.5-plus \
  --workspace /path/to/supervisor

openclaw agents add researcher \
  --model modelstudio/glm-4.7 \
  --workspace /path/to/researcher
```

## 最佳实践

1. **渐进式扩展**: 从单 Agent 开始，遇到瓶颈再拆分
2. **明确边界**: 每个 Agent 只负责一个领域
3. **结构化通信**: Agent 间传递 JSON 格式数据
4. **最小权限**: 只授予必要的工具权限

## 总结

多 Agent 架构的本质，是把"全能但平庸"的 AI，变成"专业且高效"的团队。

开始行动吧，组建你的 AI 特工队！

---

## 元数据

- **摘要**: 介绍如何用 OpenClaw 构建多 Agent 协作系统，包括架构设计、配置方法和实战案例
- **标签**: OpenClaw, Multi-Agent, AI, 自动化
- **字数**: 约 2200 字
```

### 步骤 4: Coder 验证

**Supervisor → Coder**:
```markdown
## 任务
验证文章中的代码示例是否正确

## 要求
- 检查 bash 命令语法
- 检查 JSON 配置格式
- 提供修正建议（如有问题）
```

**Coder 输出**:
```markdown
## 代码验证结果

### ✅ bash 命令
命令语法正确，参数使用规范。

### ✅ JSON 配置
格式正确，但建议：
1. 添加 `$schema` 字段便于 IDE 提示
2. workspace 路径建议使用绝对路径

### 修正后的配置
```json
{
  "$schema": "https://openclaw.ai/schema/config.json",
  "agents": {
    "list": [
      {
        "id": "supervisor",
        "model": "modelstudio/qwen3.5-plus",
        "workspace": "/app/work/swarmAgent/src/supervisor"
      }
    ]
  }
}
```
```

### 步骤 5: Supervisor 最终审核

**Supervisor 处理**:
```markdown
## 审核检查

### 内容完整性
- ✅ 有吸引人的标题
- ✅ 有引言和总结
- ✅ 结构清晰
- ✅ 包含代码示例

### 准确性
- ✅ 技术概念正确
- ✅ 代码示例已验证
- ✅ 来源已标注

### 格式
- ✅ 使用 H2/H3组织
- ✅ 列表和代码块规范
- ✅ 提供 SEO 元数据

## 最终输出

[将文章交付给用户，并附上创作过程说明]
```

## 关键要点

### 1. 任务分解

Supervisor 需要准确判断：
- 哪些步骤可以并行
- 哪些步骤必须串行
- 每个步骤的依赖关系

### 2. 信息传递

- Researcher → Writer: 结构化调研报告
- Writer → Coder: 待验证的代码片段
- Coder → Supervisor: 验证结果和修正建议

### 3. 质量控制

- 每个环节都有明确的输出标准
- Supervisor 负责最终审核
- 发现问题及时返工

## 时间估算

| 步骤 | 耗时 |
|-----|------|
| Researcher 调研 | 15-20 分钟 |
| Writer 创作 | 30-45 分钟 |
| Coder 验证 | 5-10 分钟 |
| Supervisor 审核 | 5 分钟 |
| **总计** | **55-80 分钟** |

## 优化空间

1. **并行化**: Researcher 调研时，Writer 可以先搭建框架
2. **缓存**: 常用资料可以复用，减少重复调研
3. **模板化**: 文章结构可以模板化，提高写作效率

---

*Pipeline 模式的核心：让每个环节都专业，让整体流程更顺畅*
