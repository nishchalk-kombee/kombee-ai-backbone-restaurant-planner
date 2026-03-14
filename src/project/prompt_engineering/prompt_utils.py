from pathlib import Path

import yaml


def load_prompt_template(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))
