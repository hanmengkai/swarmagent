"""session_read tool — read context.md injected by user/operator."""
from app.core.tool_registry import register_tool

SCHEMA = {
    "type": "function",
    "function": {
        "name": "session_read",
        "description": "读取当前会话的上下文文件（context.md），获取用户或运营方注入的额外指令。",
        "parameters": {
            "type": "object",
            "properties": {
                "section": {
                    "type": "string",
                    "description": "可选：只读取特定章节（暂不支持，保留扩展）",
                },
            },
            "required": [],
        },
    },
}


def handler_factory(agent_instance):
    async def handle(section: str = "") -> str:
        from app.session.manager import read_context
        content = read_context(agent_instance.session_id)
        return content or "(无额外上下文)"
    return handle


register_tool(SCHEMA, handler_factory)
