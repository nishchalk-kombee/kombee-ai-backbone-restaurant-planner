from project.llms.base import BaseLLMClient


class AnthropicClient(BaseLLMClient):
    async def generate(self, *args, **kwargs):
        raise NotImplementedError("Anthropic integration is scaffolded but not configured in this hackathon build.")
