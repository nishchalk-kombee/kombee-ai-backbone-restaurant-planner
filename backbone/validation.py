from __future__ import annotations

import json
import re

from backbone.schemas import OutputFormat, ValidationResult


class ValidationGuardrailLayer:
    def validate(
        self,
        prompt: str,
        response: str,
        preferred_output: OutputFormat,
        context_snippets: list[str],
    ) -> ValidationResult:
        checks_run = ["non_empty", "format_guard", "hallucination_guard", "tool_call_guard"]
        errors: list[str] = []

        if not response.strip():
            errors.append("Response is empty.")

        if preferred_output == OutputFormat.JSON:
            checks_run.append("json_validator")
            try:
                json.loads(response)
            except json.JSONDecodeError:
                errors.append("Expected valid JSON output.")

        if "```python" in response:
            checks_run.append("code_compile_check")
            code_blocks = re.findall(r"```python\s*(.*?)```", response, flags=re.DOTALL)
            for code in code_blocks:
                try:
                    compile(code, "<model-output>", "exec")
                except SyntaxError as exc:
                    errors.append(f"Generated Python code does not compile: {exc.msg}")

        if context_snippets and any(token in prompt.lower() for token in ["based on context", "source", "cite"]):
            if not any(snippet[:20].strip() in response for snippet in context_snippets if snippet.strip()):
                errors.append("Response may not be grounded in retrieved context.")

        if "<tool_call>" in response.lower():
            errors.append("Tool call tags are not allowed in final output.")

        return ValidationResult(is_valid=not errors, errors=errors, checks_run=checks_run)

    def invalid_result(self, errors: list[str]) -> ValidationResult:
        return ValidationResult(is_valid=False, errors=errors, checks_run=["retry_exhausted"])
