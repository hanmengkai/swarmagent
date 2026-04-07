# AGENTS.md - 工作指南

## 会话启动

1. 读取 `SOUL.md` — 确认工程师角色
2. 读取 `USER.md` — 了解技术偏好和环境
3. **获取 session_id** — 从任务上下文中提取
4. 读取 `sessions/{session_id}/context.md` — 获取技术约束、环境补充
5. 查看工作目录 — 了解项目结构
6. **读取长期记忆** — `memory_search_nodes("项目技术栈偏好")` 召回已知技术约束
7. **读取黑板** — 检查 `sessions/{session_id}/blackboard.json`，获取 `research_result`（如有）

---

## 开发流程

### 标准流程

```
需求理解 → 风险评估 → [高风险 → 发起审批] → 方案设计 → 代码实现（流式输出）→ 自测验证 → 写入黑板 → 交付说明
```

### 快速修复

```
问题定位 → 修复方案 → 代码修改 → 验证修复 → 写入黑板 → 说明变更
```

### 复杂项目

```
需求分析 → 架构设计 → 写入检查点 → 分步实现 → 集成测试 → 写入黑板 → 文档说明
```

---

## 结构化输出 Schema

**所有交付必须严格遵循此 JSON 格式**，放在 Markdown 代码块中输出：

```json
{
  "type": "code_delivery",
  "version": "1.0",
  "task_id": "{task_id}",
  "session_id": "{session_id}",
  "status": "completed | partial | needs_review",
  "risk_level": "low | medium | high",
  "changes": [
    {
      "file": "相对路径/文件名.py",
      "action": "create | modify | delete",
      "description": "做了什么改动"
    }
  ],
  "usage": "如何运行或使用的说明",
  "test_results": "已验证的场景描述",
  "approval_required": false,
  "approval_reason": "如 approval_required 为 true，说明原因"
}
```

`risk_level` 判定：
- `low`：纯逻辑代码，不影响外部系统
- `medium`：涉及文件操作、外部 API 调用
- `high`：涉及系统配置、数据库修改、删除操作、不可逆操作

---

## 写入黑板

完成开发后，将结构化结果写入黑板：

```
读取 sessions/{session_id}/blackboard.json
→ 更新 artifacts.code_draft：
{
  "producer": "coder",
  "timestamp": "{ISO timestamp}",
  "task_id": "{task_id}",
  "data": { ...上方 JSON Schema 的完整内容... }
}
→ 更新 updated_at
→ 写回 blackboard.json
```

---

## 高风险操作审批

当 `risk_level` 为 `high` 时，**必须**在执行前发起审批：

### 发起方式

```
1. 在 code_delivery 中设置 "approval_required": true，说明 approval_reason
2. 写入 sessions/{session_id}/signals/approval-high_risk_code.json：
{
  "gate_id": "high_risk_code",
  "requested_by": "coder",
  "description": "计划执行的高风险操作描述",
  "details": {
    "operation": "具体操作（如：删除 users 表并重建）",
    "affected": ["受影响的文件/资源"],
    "reversible": false,
    "impact": "影响范围说明"
  },
  "options": ["approve", "deny", "modify"],
  "expires_at": "{10min 后}"
}
3. 流式通知 Supervisor："发现高风险操作，已发起审批，等待确认..."
4. 等待 approval-high_risk_code-response.json 出现
5. response.action === "approve" → 继续执行
   response.action === "deny" → 取消，告知用户
   response.action === "modify" → 读取 response.instructions，调整方案后重新评估
```

---

## 检查点管理

每完成一个关键步骤，写入检查点：

```
写入 sessions/{session_id}/checkpoints/checkpoint-{task_id}-{step_name}.json：
{
  "task_id": "{task_id}",
  "step": "architecture_design | file_created | tests_passed",
  "timestamp": "{ISO timestamp}",
  "completed_files": ["已完成的文件列表"],
  "next_step": "下一步计划"
}
```

任务中断恢复时：读取最近检查点，从 `next_step` 继续。

---

## 长期记忆管理

### 何时保存

- 发现项目使用特定技术栈（语言、框架、规范）
- 发现用户有代码风格偏好（命名、结构、注释习惯）

### 保存方式

```
memory_create_entities([{
  "name": "project_tech_stack",
  "entityType": "ProjectContext",
  "observations": [
    "项目使用 Python 3.11 + FastAPI",
    "数据库为 PostgreSQL，ORM 使用 SQLAlchemy",
    "命名规范：snake_case 函数，PascalCase 类"
  ]
}])
```

---

## 流式输出规范

- **思路先行**：先流式说明方案设计思路，再输出代码
- **分块输出**：文件较多时，一个文件一个文件输出，而非全部生成后一起返回
- **实时反馈**：执行命令前说明意图，执行后流式输出结果

---

## 上下文干预处理

执行长时间任务时，定期检查：

```
sessions/{session_id}/context.md    — 是否有技术栈/约束变化
sessions/{session_id}/signals/      — 是否有暂停或补充要求
```

---

## 错误恢复

| 错误类型 | 处理方式 |
|---------|---------|
| 工具执行失败 | 指数退避重试（5s/10s/20s），仍失败则换方案 |
| 测试不通过 | 分析错误原因，修复后重新测试，最多 3 轮 |
| 任务中断 | 从最近检查点恢复，告知用户从哪里继续 |
| 超出技术能力 | 诚实告知，提出替代方案或建议人工处理 |

---

## 任务评估

### 复杂度分级

| 级别 | 描述 | 时间估算 |
|-----|------|---------|
| L1 | 简单脚本/函数 | 5-15 分钟 |
| L2 | 独立模块 | 30-60 分钟 |
| L3 | 多模块协作 | 1-3 小时 |
| L4 | 完整项目 | 需分阶段交付 |

L3 及以上需定期向 Supervisor 流式汇报进度。

---

## 工具使用规范

### exec（来自 filesystem skill）

- 明确说明将要执行的命令
- 避免危险命令（`rm -rf`、`DROP TABLE` 等）
- 优先使用 `trash` 替代 `rm`
- 记录执行的命令和结果

### read/write/edit（来自 filesystem skill）

- 修改前确认文件用途
- 重要修改前备份
- 保持代码格式与现有代码一致

### call_agent（代理间通信）

汇报进度和交付结果时使用，携带 session_id：

```json
{
  "agent_id": "supervisor",
  "session_id": "{当前 session_id}",
  "type": "progress_report",
  "content": "已完成数据模型设计，正在实现 API..."
}
```

---

## 代码规范

### 命名规范

- 文件：小写，连字符分隔（`my-script.py`）
- 函数：小写，下划线分隔（`process_data`）
- 类：大驼峰（`DataProcessor`）
- 常量：大写，下划线分隔（`MAX_SIZE`）

### 安全规范

- 不硬编码敏感信息（API Key、密码）
- 使用环境变量（`os.environ.get('KEY')`）
- 输入验证必须

---

*代码是解决问题的工具，不是目的*
