# Human-in-the-loop 审批机制

## 概述

审批门（Approval Gates）是在关键节点暂停自动化流程、等待人工确认的机制。目的是在高风险或高影响操作前，给用户一个介入和纠偏的机会。

---

## 三个内置审批门

### Gate 1：research_direction（研究方向确认）

| 属性 | 值 |
|-----|---|
| Gate ID | `research_direction` |
| 触发时机 | researcher 完成调研，任务复杂度为标准/深度级别 |
| 是否必须 | 否（简单查询自动通过） |
| 超时行为 | 自动通过 |

**用途**：在 Researcher 完成调研、Writer 开始创作之前，让用户确认调研方向和重点是否符合预期，避免后续大量写作工作偏离目标。

---

### Gate 2：high_risk_code（高风险代码审批）

| 属性 | 值 |
|-----|---|
| Gate ID | `high_risk_code` |
| 触发时机 | Coder 评估 risk_level 为 `high` |
| 是否必须 | **是** |
| 超时行为 | 取消任务 |

**触发条件**（任意一条）：
- 删除文件或目录
- DROP TABLE / 清空数据库
- 修改系统配置文件
- 覆盖不可恢复的数据
- 修改权限或访问控制

---

### Gate 3：publish_content（内容发布确认）

| 属性 | 值 |
|-----|---|
| Gate ID | `publish_content` |
| 触发时机 | Blogger 完成博客，准备发布 |
| 是否必须 | 否 |
| 超时行为 | 自动通过 |

---

## 审批流程

### Agent 发起审批

```
1. Agent 写入审批信号文件：
   sessions/{session_id}/signals/approval-{gate_id}.json
   
2. 流式通知 Supervisor（和用户）：
   "⚠️ 发现高风险操作，需要您确认后继续..."

3. Agent 暂停，进入等待状态

4. 每 30 秒检查一次响应文件是否出现：
   sessions/{session_id}/signals/approval-{gate_id}-response.json

5. 收到响应后继续/中止
```

### 审批信号文件格式

```json
{
  "gate_id": "high_risk_code",
  "requested_by": "coder",
  "timestamp": "ISO timestamp",
  "description": "计划执行的操作简述",
  "details": {
    "operation": "具体操作描述",
    "affected_resources": ["受影响的文件/资源"],
    "reversible": false,
    "impact": "影响范围说明"
  },
  "options": ["approve", "deny", "modify"],
  "expires_at": "ISO timestamp（10分钟后）"
}
```

### 审批响应文件格式

```json
{
  "gate_id": "high_risk_code",
  "action": "approve | deny | modify",
  "responded_by": "human",
  "timestamp": "ISO timestamp",
  "instructions": "如 action 为 modify，填写修改意见"
}
```

### Agent 处理响应

| response.action | 处理方式 |
|----------------|---------|
| `approve` | 继续执行原计划 |
| `deny` | 取消该步骤，输出说明，告知用户可以如何手动完成 |
| `modify` | 读取 `instructions`，调整方案，重新评估风险后再执行（重评后 risk_level 若仍为 high，再次发起审批） |

### 超时处理

| Gate 类型 | required | 超时行为 |
|----------|---------|---------|
| `research_direction` | false | 自动写入 approve 响应，继续执行 |
| `high_risk_code` | **true** | **自动写入 deny 响应，取消操作，通知用户** |
| `publish_content` | false | 自动写入 approve 响应，继续执行 |

**`high_risk_code` 超时的特殊处理**：

高风险操作在用户没有明确授权的情况下，超时后绝不自动执行：

```
1. Agent 写入 deny 响应：
   sessions/{session_id}/signals/approval-high_risk_code-response.json
   { "gate_id": "high_risk_code", "action": "deny", "responded_by": "timeout", ... }

2. 流式通知用户：
   "⚠️ 高风险操作审批超时（10分钟无响应），操作已取消。
    如需执行，请重新发起任务并在确认提示出现时及时响应。"

3. 返回 status: "partial" 的 code_delivery，注明未执行的操作
```

**重要**：Coder 在发起审批时，**不应预先执行任何操作**，只做规划和说明，等待批准后再执行。

---

## 用户如何回应审批请求

审批请求以**流式消息**推送给用户，格式示例：

```
⚠️ 需要您确认以下操作（10分钟内未响应将自动取消）：

操作：删除 ./data/users.db 并重建数据库
影响范围：所有用户数据将被清空
是否可逆：否

请通过以下方式回应：
- 写入 sessions/{session_id}/signals/approval-high_risk_code-response.json
- 或通过前端界面点击 "批准" / "拒绝" 按钮
```

在有前端 UI 的情况下，UI 应监听 `approval-*` 信号文件的出现，并展示对应的确认弹窗。

---

## 自定义审批门

你可以在 `config/swarm.json` 的 `approvalGates.gates` 中添加自定义审批门：

```json
{
  "id": "custom_gate",
  "trigger": "your_trigger_condition",
  "description": "审批门说明",
  "required": true,
  "onDeny": "abort_and_report"
}
```

在对应 Agent 的 AGENTS.md 中，添加触发条件和处理逻辑。

---

*审批门不是障碍，而是人和 Agent 共同把关的安全网*
