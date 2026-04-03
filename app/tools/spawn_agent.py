"""spawn_agent tool — parallel task execution without blocking."""
import asyncio
from app.core.tool_registry import register_tool

SCHEMA = {
    "type": "function",
    "function": {
        "name": "spawn_agent",
        "description": "并行启动专家 agent 处理独立子任务，不阻塞当前流程。适用于可并行的多个子任务。",
        "parameters": {
            "type": "object",
            "properties": {
                "agent_id": {
                    "type": "string",
                    "enum": ["researcher", "writer", "coder", "blogger"],
                    "description": "目标 agent ID",
                },
                "task": {
                    "type": "string",
                    "description": "任务描述",
                },
                "timeout": {
                    "type": "integer",
                    "description": "超时时间（秒），默认 300",
                    "default": 300,
                },
            },
            "required": ["agent_id", "task"],
        },
    },
}


def handler_factory(agent_instance):
    async def handle(agent_id: str, task: str, timeout: int = 300) -> str:
        from app.core.config import get_agent_config
        from app.core.specialist import SpecialistAgent

        try:
            config = get_agent_config(agent_id)
            specialist = SpecialistAgent(config, agent_instance.session_id, agent_instance.emitter)

            result = await asyncio.wait_for(specialist.run(task, history=[]), timeout=timeout)
            return result
        except asyncio.TimeoutError:
            return f"[超时] {agent_id} 任务执行超过 {timeout} 秒"
        except Exception as e:
            return f"[错误] {str(e)}"

    return handle


register_tool(SCHEMA, handler_factory)
