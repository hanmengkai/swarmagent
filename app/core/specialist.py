"""SpecialistAgent — researcher, writer, coder, blogger."""
from app.core.agent import Agent
from app.core.config import AgentConfig
from app.sse.emitter import SSEEmitter


class SpecialistAgent(Agent):
    """Specialist agents are leaf nodes — they execute tasks but don't delegate further."""

    def __init__(self, config: AgentConfig, session_id: str, emitter: SSEEmitter):
        super().__init__(config, session_id, emitter)

    async def delegate_to(self, agent_id: str, task: str, reason: str = "") -> str:
        """Specialists don't delegate; return a clear error."""
        return f"[{self.agent_id}] 专家 agent 不支持二次委派（尝试调用 {agent_id}）"
