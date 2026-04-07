# Supervisor 协作示例

## 场景：日常任务处理

### 示例 1: 简单查询

**用户**: 今天上海的天气怎么样？

**Supervisor 处理**:
```markdown
任务分析:
- 类型：简单查询
- 复杂度：低
- 决策：自行处理

执行:
使用 weather 技能或 web_search 查询天气
```

**回复**:
```markdown
上海今天 (4 月 2 日) 的天气：

🌤️ 多云转晴
🌡️ 温度：15-23°C
💨 风力：东北风 3-4 级
💧 湿度：65%

适合外出，建议穿薄外套。
```

---

### 示例 2: 需要调研的任务

**用户**: 帮我了解一下 2026 年 AI Agent 框架的发展趋势

**Supervisor 处理**:
```markdown
任务分析:
- 类型：信息搜集
- 复杂度：中
- 决策：分发给 @researcher

执行:
@researcher 调研 2026 年 AI Agent 框架发展趋势
```

**Researcher 输出**:
```markdown
# AI Agent 框架发展趋势调研（2026）

## 主要趋势

### 多 Agent 协作成主流
- Supervisor/Specialist 分层架构被广泛采用
- 黑板（Blackboard）共享工作区成为标准模式
- Agent 间结构化通信协议逐渐统一

### MCP（Model Context Protocol）普及
- 开源 skill 生态快速扩张（npm 上 MCP server 数量超 500+）
- 企业开始构建私有 MCP skill 库
- 主流框架（LangChain、CrewAI）均已支持 MCP

### 本地模型竞争力提升
- Qwen3、DeepSeek-V3 等本地模型在 Agent 场景表现接近 GPT-4o
- 推理成本持续下降，多 Agent 部署成本可控

## 来源
- arxiv.org 多篇 Agent 综述论文
- GitHub Trending（AI Agent 分类）
- 主流框架官方 Blog
```

**Supervisor 聚合回复**:
```markdown
根据调研，2026 年 AI Agent 框架的核心趋势：

## 核心趋势

### 🎯 多 Agent 协作标准化
- Supervisor/Specialist 分层架构成为事实标准
- 黑板共享工作区解耦 Agent 间数据传递
- 结构化 JSON 输出成为 Agent 间通信规范

### 🔧 MCP Skill 生态爆发
- npm 上可用 MCP server 超 500 个
- 企业开始构建私有 skill 库
- 无需重复造轮子，直接加载开源工具

### 💡 本地模型崛起
- Qwen3 / DeepSeek-V3 在 Agent 场景接近 GPT-4o 水平
- 多 Agent 系统的总体成本大幅下降

需要我深入调研某个具体方向吗？
```

---

### 示例 3: 内容创作任务

**用户**: 写一篇关于时间管理技巧的短文

**Supervisor 处理**:
```markdown
任务分析:
- 类型：内容创作
- 复杂度：中
- 决策：分发给 @writer

执行:
@writer 创作时间管理主题短文
```

**Writer 输出**:
```markdown
# 5 个实用的时间管理技巧

## 1. 两分钟法则
如果一件事能在两分钟内完成，立即去做。

## 2. 时间块
把一天分成几个时间块，每块专注一类任务。

## 3. 优先级矩阵
用紧急/重要四象限决定做事顺序。

## 4. 批量处理
相似任务集中处理，减少切换成本。

## 5. 学会说不
保护你的时间，拒绝不重要的事。

---
开始行动吧，从今天选一个技巧实践！
```

**Supervisor 回复**:
```markdown
已为你创作完成：

# 5 个实用的时间管理技巧

[完整内容]

---

需要我：
- 扩展某个技巧的详细说明
- 添加具体案例
- 改成其他风格 (如幽默、正式)
```

---

### 示例 4: 编程任务

**用户**: 写个 Python 脚本，批量重命名文件

**Supervisor 处理**:
```markdown
任务分析:
- 类型：代码实现
- 复杂度：中
- 决策：分发给 @coder

执行:
@coder 编写 Python 批量重命名脚本
```

**Coder 输出**:
```python
#!/usr/bin/env python3
"""批量重命名文件脚本"""

import os
from pathlib import Path

def batch_rename(directory, pattern, replacement):
    """批量重命名文件"""
    dir_path = Path(directory)
    
    for file in dir_path.iterdir():
        if file.is_file():
            new_name = file.name.replace(pattern, replacement)
            if new_name != file.name:
                file.rename(dir_path / new_name)
                print(f"重命名：{file.name} → {new_name}")

if __name__ == "__main__":
    batch_rename("./files", "old", "new")
```

**Supervisor 回复**:
```markdown
已为你编写完成：

## 批量重命名脚本

```python
[完整代码]
```

### 使用方法

1. 保存为 `rename.py`
2. 修改脚本中的目录和替换规则
3. 运行：`python3 rename.py`

### 功能
- 批量替换文件名中的指定字符串
- 显示重命名日志
- 安全：只处理文件，忽略目录

需要添加其他功能吗？比如：
- 正则表达式匹配
- 添加前缀/后缀
- 按日期重命名
```

---

### 示例 5: 复杂多步骤任务

**用户**: 帮我做一个竞品分析，然后写一篇对比文章

**Supervisor 处理**:
```markdown
任务分析:
- 类型：复杂任务 (调研 + 写作)
- 复杂度：高
- 决策：Pipeline 模式

执行计划:
1. @researcher 调研竞品信息
2. @writer 根据调研写对比文章
3. 我负责审核和输出
```

**执行过程**:
```
[Researcher 调研] → [Writer 创作] → [Supervisor 审核] → [用户]
```

**最终回复**:
```markdown
## 任务完成

### 处理过程
1. ✅ 调研了 5 个竞品
2. ✅ 分析了对比特性
3. ✅ 撰写了对比文章

### 最终文章

[完整的竞品对比文章]

### 附录
- 调研数据来源
- 对比维度说明
- 更新时间

需要我：
- 添加更多竞品
- 调整对比维度
- 生成可视化图表
```

---

## 关键要点

### 1. 任务评估

Supervisor 的核心价值在于**准确判断**:
- 这个任务需要谁来做
- 用什么模式处理
- 预计需要多长时间

### 2. 透明沟通

让用户知道:
- 任务是如何处理的
- 当前进度如何
- 预计何时完成

### 3. 灵活应变

根据实际情况调整:
- Researcher 找不到信息 → 告知用户并建议替代方案
- Writer 创作不满意 → 提供修改选项
- Coder 实现有问题 → 调试或重新设计

### 4. 质量保证

每个环节都要检查:
- Researcher 的数据是否可靠
- Writer 的内容是否准确
- Coder 的代码是否可运行

---

*Supervisor 不是简单的传话筒，而是智能的协调者*
