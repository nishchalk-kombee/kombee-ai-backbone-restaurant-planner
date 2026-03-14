def chain_prompts(*prompts: str) -> str:
    return "\n\n---\n\n".join(prompts)
