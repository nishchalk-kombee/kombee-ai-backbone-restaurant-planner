import unittest

from project.agents.task_agent import TaskAgent


class AgentSmokeTests(unittest.IsolatedAsyncioTestCase):
    async def test_task_agent_returns_response(self):
        agent = TaskAgent()
        result = await agent.run("Summarize the restaurant planning objective in one line.")
        self.assertTrue(hasattr(result, "response"))
