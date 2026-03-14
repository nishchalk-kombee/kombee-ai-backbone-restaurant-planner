def validate_non_empty_text(value: str) -> str:
    if not value or not value.strip():
        raise ValueError("Value cannot be empty.")
    return value.strip()
