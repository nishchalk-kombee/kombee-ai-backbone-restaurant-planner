from backbone.schemas import OrchestrationRequest, OutputFormat
from project.agents.base_agent import BaseAgent
from project.agents.orchestrator import get_orchestrator


class TaskAgent(BaseAgent):
    async def run(self, prompt: str, preferred_output: OutputFormat = OutputFormat.MARKDOWN):
        orchestrator = get_orchestrator()
        return await orchestrator.handle(
            OrchestrationRequest(user_prompt=prompt, preferred_output=preferred_output)
        )
