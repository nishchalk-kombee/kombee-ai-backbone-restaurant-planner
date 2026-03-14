from project.llms.base import BaseLLMClient


class LocalModelClient(BaseLLMClient):
    async def generate(self, *args, **kwargs):
        raise NotImplementedError("Local model integration is scaffolded but not configured in this hackathon build.")
