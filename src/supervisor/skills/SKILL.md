# 任务分发助手 - 快速任务分发决策

## 触发条件

当 supervisor 需要决定将任务分发给哪个子 Agent 时使用。

**触发词**: 分发、分发任务、路由、dispatch、谁来处理

## 功能说明

根据任务特征快速推荐目标 Agent，提供分发决策支持。

## 决策规则

| 任务特征 | 目标 Agent | 理由 |
|---------|-----------|------|
| 需要搜索信息 | researcher | 专业的信息搜集能力 |
| 需要写文章/文案 | writer | 内容创作专家 |
| 需要写代码/脚本 | coder | 代码实现能力 |
| 需要翻译 | translator | 语言专家（如有配置）|
| 需要数据分析 | analyst | 数据洞察能力（如有配置）|
| 需要质量检查 | reviewer | 审核专家（如有配置）|
| 简单问答/闲聊 | supervisor | 无需分发，自行处理 |
| 多步骤复杂任务 | supervisor | 需要协调多个 Agent |

## 多维度任务判断

当任务涉及多个维度时，按以下优先级判断：

1. **核心目标**: 任务最终产出是什么？
2. **主要工作量**: 哪部分工作最耗时？
3. **专业要求**: 哪个 Agent 最擅长？

### 示例判断

| 任务 | 核心目标 | 推荐 Agent |
|-----|---------|-----------|
| "调研市场并写报告" | 报告（创作）| writer（但先由 researcher 调研）|
| "分析竞品代码" | 代码理解 | coder |
| "写一个爬虫脚本" | 代码产出 | coder |
| "翻译技术文档" | 翻译 | translator |

## 复杂任务分解

对于复杂任务，按 Pipeline 或 Parallel 模式分解：

### Pipeline 模式（顺序执行）
```
调研类任务 → research → writer → output
代码类任务 → coder → reviewer → output
```

### Parallel 模式（并行执行）
```
多对象分析 → [researcher 1, researcher 2, ...] → supervisor 聚合
```

## 使用方法

### 输入
任务描述文本

### 输出

```json
{
  "recommendAgent": "<agentId>",
  "reason": "<推荐理由>",
  "alternatives": ["<备选Agent>"],
  "pipeline": ["<如果需要多步骤>"]
}
```

## 示例

**输入**: 帮我调研一下 OpenClaw 的最新功能

**输出**:
```json
{
  "recommendAgent": "researcher",
  "reason": "任务需要搜索和整理信息，产出调研报告",
  "alternatives": [],
  "pipeline": null
}
```

**输入**: 写一篇关于 AI 多 Agent 架构的技术博客

**输出**:
```json
{
  "recommendAgent": "writer",
  "reason": "核心目标是文章创作",
  "alternatives": [],
  "pipeline": ["researcher", "writer", "coder", "supervisor"]
}
```

**输入**: 分析 ChatGPT、Claude、Gemini 三个 AI 的特点

**输出**:
```json
{
  "recommendAgent": "researcher",
  "reason": "需要搜集多个产品的信息",
  "alternatives": ["analyst"],
  "pipeline": null,
  "parallel": ["ChatGPT", "Claude", "Gemini"]
}
```

## 注意事项

- 不要过度分发，简单任务自行处理
- 分发时提供足够的背景信息给子 Agent
- 考虑成本，能用轻量模型就不用重型模型

---

*让对的人做对的事*