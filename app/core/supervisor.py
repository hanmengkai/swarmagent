"""SupervisorAgent — orchestrates specialist agents via call_agent tool."""
from app.core.agent import Agent
from app.core.config import AgentConfig, get_agent_config
from app.core.specialist import SpecialistAgent
from app.sse.emitter import SSEEmitter


class SupervisorAgent(Agent):
    def __init__(self, config: AgentConfig, session_id: str, emitter: SSEEmitter):
        super().__init__(config, session_id, emitter)

    async def delegate_to(self, agent_id: str, task: str, reason: str = "") -> str:
        """Called by call_agent tool — spin up a SpecialistAgent and run it."""
        await self.emitter.emit_agent_switch(self.agent_id, agent_id, reason)

        try:
            specialist_config = get_agent_config(agent_id)
        except ValueError:
            return f"[错误] 未知 agent: {agent_id}"

        specialist = SpecialistAgent(
            config=specialist_config,
            session_id=self.session_id,
            emitter=self.emitter,  # share the same emitter for seamless streaming
        )

        result = await specialist.run(task, history=[])

        # Switch back to supervisor perspective
        await self.emitter.emit_agent_switch(agent_id, self.agent_id, "任务完成，返回协调者")

        return result
