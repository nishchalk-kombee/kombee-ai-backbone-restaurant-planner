from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

from backbone.config import Settings
from backbone.schemas import ExecutionMetadata, ModelExecutionPlan, ModelExecutionResult


class ModelClient(Protocol):
    async def generate(self, plan: ModelExecutionPlan, prompt: str, system_prompt: str) -> ModelExecutionResult:
        ...


@dataclass
class GeminiModelClient:
    settings: Settings

    async def generate(self, plan: ModelExecutionPlan, prompt: str, system_prompt: str) -> ModelExecutionResult:
        api_keys = self.settings.google_api_keys
        if not api_keys:
            raise RuntimeError("GOOGLE_API_KEY is missing or still set to the placeholder value.")

        key_failures: list[str] = []

        for index, api_key in enumerate(api_keys, start=1):
            try:
                response = await self._invoke_gemini(api_key, plan, prompt, system_prompt)
                content = response.content if isinstance(response.content, str) else json.dumps(response.content)
                usage = getattr(response, "usage_metadata", {}) or {}
                response_metadata = dict(getattr(response, "response_metadata", {}) or {})
                response_metadata["api_key_index"] = index
                response_metadata["api_keys_configured"] = len(api_keys)
                if key_failures:
                    response_metadata["failed_key_attempts"] = key_failures

                return ModelExecutionResult(
                    content=content,
                    model_name=plan.model_name,
                    token_usage={
                        "input_tokens": int(usage.get("input_tokens", 0)),
                        "output_tokens": int(usage.get("output_tokens", 0)),
                        "total_tokens": int(usage.get("total_tokens", 0)),
                    },
                    estimated_cost_usd=0.0,
                    execution=ExecutionMetadata(
                        provider="gemini",
                        fallback_used=index > 1,
                        fallback_reason=key_failures[-1] if key_failures else None,
                        finish_reason=str(response_metadata.get("finish_reason")) if response_metadata.get("finish_reason") else None,
                        raw_response_metadata=response_metadata,
                    ),
                )
            except Exception as exc:
                key_failures.append(f"key[{index}] failed: {exc}")

        raise RuntimeError(
            "All configured Gemini API keys failed. "
            + " | ".join(key_failures)
        )

    async def _invoke_gemini(self, api_key: str, plan: ModelExecutionPlan, prompt: str, system_prompt: str):
        from langchain_core.messages import HumanMessage, SystemMessage
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=plan.model_name,
            google_api_key=api_key,
            temperature=plan.temperature,
        )
        return await llm.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=prompt),
            ]
        )


class MockModelClient:
    """Local fallback so the backbone is testable without external API access."""

    async def generate(self, plan: ModelExecutionPlan, prompt: str, system_prompt: str) -> ModelExecutionResult:
        return self.build_result(plan, prompt, fallback_reason=None)

    def build_result(
        self,
        plan: ModelExecutionPlan,
        prompt: str,
        fallback_reason: str | None,
    ) -> ModelExecutionResult:
        content = (
            f"[mock:{plan.model_name}] Request handled in local fallback mode.\n"
            f"Task route: {plan.route_reason}\n"
            f"Fallback reason: {fallback_reason or 'Mock mode requested explicitly.'}\n"
            f"User prompt: {prompt}"
        )
        return ModelExecutionResult(
            content=content,
            model_name=f"{plan.model_name}-mock",
            token_usage={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
            estimated_cost_usd=0.0,
            execution=ExecutionMetadata(
                provider="mock",
                fallback_used=True,
                fallback_reason=fallback_reason,
                raw_response_metadata={},
            ),
        )


class MultiModelExecutionLayer:
    def __init__(self, default_client: GeminiModelClient, fallback_client: MockModelClient):
        self.default_client = default_client
        self.fallback_client = fallback_client

    async def execute(self, plan: ModelExecutionPlan, prompt: str, system_prompt: str) -> ModelExecutionResult:
        try:
            return await self.default_client.generate(plan, prompt, system_prompt)
        except Exception as exc:
            return self.fallback_client.build_result(plan, prompt, fallback_reason=str(exc))

    # Future multi-model routing slots required by the hackathon spec:
    # reasoning_client = ChatOpenAI(model="gpt-4o")  # Example only
    # coding_client = ChatAnthropic(model="claude-3-7-sonnet")  # Example only
    # lightweight_client = ChatGoogleGenerativeAI(model="gemini-2.0-flash-lite")
