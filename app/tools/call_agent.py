"""call_agent tool — lets supervisor delegate tasks to specialist agents."""
from app.core.tool_registry import register_tool

SCHEMA = {
    "type": "function",
    "function": {
        "name": "call_agent",
        "description": (
            "将子任务委派给专家 agent 并等待其完成。"
            "适用于：信息调研(researcher)、文章写作(writer)、"
            "代码实现(coder)、博客生成(blogger)。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "agent_id": {
                    "type": "string",
                    "enum": ["researcher", "writer", "coder", "blogger"],
                    "description": "目标 agent 的 ID",
                },
                "task": {
                    "type": "string",
                    "description": "给目标 agent 的任务描述，需清晰具体",
                },
                "reason": {
                    "type": "string",
                    "description": "委派原因（用于日志展示）",
                },
            },
            "required": ["agent_id", "task"],
        },
    },
}


def handler_factory(agent_instance):
    """Returns the actual async handler bound to the supervisor agent."""
    async def handle(agent_id: str, task: str, reason: str = "") -> str:
        return await agent_instance.delegate_to(agent_id, task, reason)
    return handle


register_tool(SCHEMA, handler_factory)
