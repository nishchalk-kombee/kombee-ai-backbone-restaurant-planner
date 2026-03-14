from backbone.schemas import OutputFormat
from project.agents.task_agent import TaskAgent


class ChatAgent(TaskAgent):
    async def run(self, prompt: str, preferred_output: OutputFormat = OutputFormat.MARKDOWN):
        return await super().run(prompt, preferred_output=preferred_output)
