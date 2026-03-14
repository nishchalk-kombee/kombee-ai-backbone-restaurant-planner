from project.llms.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    async def generate(self, *args, **kwargs):
        raise NotImplementedError("OpenAI integration is scaffolded but not configured in this hackathon build.")
