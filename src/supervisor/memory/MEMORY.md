# MEMORY.md - 长期记忆示例

## 项目背景

用户正在构建蜂群 Agent 系统模板，目标是提供一个可复用的多 Agent 协作框架。

## 关键决策

### 2026-04-02
- 确定了 4 个核心 Agent：supervisor、researcher、writer、coder
- 选择了 4 种协作模式：Supervisor、Router、Pipeline、Parallel
- 模型分配策略：协调用 qwen3.5-plus，调研用 glm-4.7，编码用 qwen3-coder-plus

## 用户偏好

- 语言：中文
- 技能安装：ClawHub > 自建
- 文档风格：结构化、实用导向

## 技术栈

- OpenClaw 2026.2+
- 模型：modelstudio 系列
- 工作目录：/app/work/swarmAgent

---

*定期更新，保留重要信息*