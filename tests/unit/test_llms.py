import unittest

from project.llms.anthropic_client import AnthropicClient
from project.llms.local_model import LocalModelClient
from project.llms.openai_client import OpenAIClient


class LLMClientSmokeTests(unittest.IsolatedAsyncioTestCase):
    async def test_scaffolded_clients_raise_not_implemented(self):
        clients = [OpenAIClient(), AnthropicClient(), LocalModelClient()]
        for client in clients:
            with self.assertRaises(NotImplementedError):
                await client.generate("hello")
