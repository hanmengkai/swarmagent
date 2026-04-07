# Contributing to SwarmAgent

感谢你对 SwarmAgent 的兴趣！欢迎任何形式的贡献。

## 如何贡献

### 报告问题

使用 [GitHub Issues](../../issues) 报告 bug 或提出功能请求，请提供：
- 清晰的问题描述
- 复现步骤（如适用）
- 期望行为 vs 实际行为
- 环境信息（OS、模型提供商、框架）

### 提交代码

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/my-feature`
3. 提交更改：`git commit -m 'feat: add my feature'`
4. 推送到分支：`git push origin feature/my-feature`
5. 开启 Pull Request

### 添加新 Agent

参考 [variants/agent-creation-guide.md](variants/agent-creation-guide.md) 创建新 Agent，并确保：
- 包含完整的 `SOUL.md`、`USER.md`、`AGENTS.md`、`HEARTBEAT.md`
- `AGENTS.md` 遵循标准模板（含黑板、Memory、错误恢复规范）
- 在 `variants/` 目录提供对应的示例文件

### 改进文档

文档在 `docs/` 目录，欢迎修正错误、补充示例、改善表达。

## 开发规范

### 提交信息格式

```
<type>: <描述>

type 可选值：
  feat     新功能
  fix      Bug 修复
  docs     文档修改
  refactor 重构
  chore    其他
```

### 配置文件修改

修改 `config/swarm.json` 时，同步更新 `config/swarm.schema.json` 中的对应定义。

### 文档规范

- 所有新文档使用中文
- 代码块标注语言（\`\`\`json、\`\`\`bash 等）
- 新文档在 `README.md` 的"快速了解特性"中添加链接

## 本地运行

```bash
cp .env.example .env     # 填入你的 API Key
pip install -r requirements.txt
python main.py           # 启动服务（http://localhost:8000）
pytest test_core.py -v   # 运行测试
```

---

*每一个贡献，无论大小，都让这个项目变得更好*
