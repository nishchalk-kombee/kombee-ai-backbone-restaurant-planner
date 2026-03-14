def build_few_shot_prompt(examples: list[str], prompt: str) -> str:
    return "\n\n".join([*examples, prompt])
