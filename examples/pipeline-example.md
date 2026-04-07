# Pipeline 协作模式示例

## 场景：技术博客文章创作

### 任务描述

创作一篇关于"多 Agent 架构设计"的技术博客文章。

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
> 帮我写一篇关于多 Agent 架构设计的技术博客

**Supervisor 处理**:
```markdown
任务分析:
- 类型：技术文章创作
- 需要：资料调研 + 内容写作 + 代码验证
- 模式：Pipeline

执行计划:
1. @researcher 调研多 Agent 架构相关资料
2. @writer 根据调研结果撰写文章
3. @coder 验证文章中的代码示例
4. 我负责最终审核和输出
```

### 步骤 2: Researcher 调研

**Supervisor → Researcher** (任务消息):
```json
{
  "type": "task",
  "from": "supervisor",
  "to": "researcher",
  "session_id": "sess-abc123",
  "blackboard_key": "artifacts.research_result",
  "payload": {
    "task": "调研多 Agent 架构相关资料",
    "requirements": [
      "核心概念与设计模式",
      "主流框架对比（MetaGPT/CrewAI/AutoGen）",
      "实际应用场景与最佳实践",
      "标注来源链接"
    ]
  }
}
```

**Researcher 输出** (结构化 JSON 写入黑板):
```json
{
  "type": "research_result",
  "status": "completed",
  "confidence": "high",
  "summary": "多 Agent 架构通过角色分工实现 AI 协作，主流模式有 Supervisor、Pipeline、Parallel 三种。",
  "key_findings": [
    "Supervisor 模式适合复杂任务的统一协调",
    "Pipeline 模式适合有明确先后依赖的多步骤任务",
    "Parallel 模式适合可独立执行的子任务集合",
    "黑板（Blackboard）模式能有效解耦 Agent 间的数据传递"
  ],
  "sources": [
    "https://arxiv.org/abs/2308.00352 - AgentVerse: Facilitating Multi-Agent Collaboration",
    "https://arxiv.org/abs/2309.07870 - MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework"
  ],
  "caveats": ["框架版本更新较快，建议结合官方文档使用"],
  "full_report": "..."
}
```

### 步骤 3: Writer 创作

**Supervisor → Writer**:
```markdown
## 任务
根据调研结果撰写技术博客文章

## 要求
- 标题吸引人
- 结构清晰（H2/H3 组织）
- 包含代码示例
- 字数 2000-2500
- 适合技术读者
- 提供 SEO 元数据
```

**Writer 先读黑板获取调研结果**，然后输出（部分）:
```markdown
# 打造你的 AI 特工队：多 Agent 架构实战指南

## 引言

你是否经历过这样的场景：让 AI 助手写篇文章，它却开始跟你讨论代码逻辑；让它查资料，它却纠结于格式细节...

问题不在于 AI 不够聪明，而在于你让它一个人干了整个团队的活。

今天，我们来聊聊如何通过多 Agent 架构，组建一支高效的 AI 特工队。

## 为什么需要多 Agent？

### 单 Agent 的三大瓶颈

1. **记忆膨胀**: 随着使用，上下文越积越多，响应变慢
2. **上下文污染**: 不同领域知识相互干扰
3. **成本失控**: 每次对话都携带无关背景，token 消耗激增

### 多 Agent 的核心哲学

让专业的人做专业的事：
- 研究员只负责搜集信息
- 写作者只负责内容创作
- 工程师只负责代码实现

## 三种协作模式

### 1. Supervisor 模式

中心化协调，适合跨领域复杂任务。

```
用户 → Supervisor → [Researcher / Writer / Coder] → Supervisor → 用户
```

### 2. Pipeline 模式

链式流水线，前一步的输出是后一步的输入。

```
Researcher → Writer → Coder → 用户
```

### 3. Parallel 模式

并行执行，结果聚合，适合可拆分的子任务。

```
Supervisor → [Researcher-A / Researcher-B / Researcher-C] → 聚合 → 用户
```

## 黑板：解耦 Agent 通信的关键

黑板（Blackboard）是所有 Agent 共享的工作区，存储各阶段产出。

```json
{
  "artifacts": {
    "research_result": { "status": "completed", ... },
    "content_draft":   { "status": "completed", ... }
  }
}
```

下游 Agent 直接读黑板，无需 Supervisor 手动转发数据。

---

*（文章完整内容约 2200 字）*
```

### 步骤 4: Coder 验证

**Supervisor → Coder**:
```markdown
## 任务
验证文章中的代码示例是否正确

## 要求
- 检查代码语法
- 检查 JSON 配置格式
- 提供修正建议（如有问题）
```

**Coder 输出**:
```markdown
## 代码验证结果

### ✅ 架构示意图（ASCII）
格式正确，无需修改。

### ✅ JSON 黑板示例
格式正确，建议：
1. 补充 `timestamp` 字段便于新鲜度检查
2. `status` 枚举值建议添加 `"partial"` 选项

### 修正后的配置示例
```json
{
  "artifacts": {
    "research_result": {
      "status": "completed",
      "timestamp": "2026-04-03T10:30:00Z",
      "agent": "researcher",
      "data": { ... }
    }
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
- ✅ 使用 H2/H3 组织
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

### 2. 黑板传递（推荐）

不要让 Supervisor 手动转发 Researcher 的结果给 Writer——让 Writer 直接读黑板：

```
❌ Supervisor 收到 research_result → 手动粘贴给 Writer
✅ Writer 读黑板 artifacts.research_result → 直接使用
```

### 3. 质量控制

- 每个环节都有明确的输出标准（JSON Schema）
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
2. **黑板复用**: 同 session 内已调研的资料直接复用，无需重新调研
3. **模板化**: 文章结构可以模板化，提高写作效率

---

*Pipeline 模式的核心：让每个环节都专业，让整体流程更顺畅*
