import unittest

from project.prompt_engineering.chain import chain_prompts
from project.prompt_engineering.few_shot import build_few_shot_prompt


class PromptSmokeTests(unittest.TestCase):
    def test_chain_prompts_joins_sections(self):
        self.assertEqual(chain_prompts("a", "b"), "a\n\n---\n\nb")

    def test_few_shot_prompt_appends_examples(self):
        prompt = build_few_shot_prompt(["one", "two"], "three")
        self.assertEqual(prompt, "one\n\ntwo\n\nthree")
