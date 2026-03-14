import json
import tempfile
import unittest
from pathlib import Path

from backbone.classification import UseCaseClassifier
from backbone.config import Settings
from backbone.context_builder import ContextBuilder
from backbone.formatter import ResponseFormatter
from backbone.models import GeminiModelClient, MockModelClient, MultiModelExecutionLayer
from backbone.observability import ObservabilityLogger
from backbone.orchestrator import AIOrchestrator
from backbone.policy import CostPolicyEngine, RiskComplianceValidator, TaskComplexityEngine
from backbone.routing import ModelRouter
from backbone.schemas import ExecutionMetadata, ModelExecutionPlan, ModelExecutionResult, OrchestrationRequest, OutputFormat, TaskType
from backbone.validation import ValidationGuardrailLayer


class DummySettings:
    monthly_budget_usd = 50.0
    enable_rag = False
    vector_provider = "faiss"
    vector_store_path = "data/vector_store"
    lightweight_model = "gemini-lite"
    reasoning_model = "gemini-reasoning"
    coding_model = "gemini-coding"


class FailingOnceClient:
    def __init__(self) -> None:
        self.calls = 0

    async def generate(self, plan, prompt, system_prompt):
        del plan, prompt, system_prompt
        self.calls += 1
        if self.calls == 1:
            return ModelExecutionResult(
                content='{"broken": ',
                model_name="test-model",
                token_usage={"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
                estimated_cost_usd=0.0,
                execution=ExecutionMetadata(provider="gemini"),
            )

        return ModelExecutionResult(
            content='{"status": "ok"}',
            model_name="test-model",
            token_usage={"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
            estimated_cost_usd=0.0,
            execution=ExecutionMetadata(
                provider="gemini",
                finish_reason="STOP",
                raw_response_metadata={"finish_reason": "STOP"},
            ),
        )


class MultiModelExecutionLayerTestDouble(MultiModelExecutionLayer):
    def __init__(self, client):
        self.default_client = client
        self.fallback_client = MockModelClient()


class GeminiKeyFallbackClient(GeminiModelClient):
    def __init__(self, settings, failing_keys=None):
        super().__init__(settings)
        self.failing_keys = set(failing_keys or [])

    async def _invoke_gemini(self, api_key, plan, prompt, system_prompt):
        del plan, prompt, system_prompt
        if api_key in self.failing_keys:
            raise RuntimeError(f"{api_key} rejected")

        class FakeResponse:
            content = "real gemini response"
            usage_metadata = {"input_tokens": 11, "output_tokens": 7, "total_tokens": 18}
            response_metadata = {"finish_reason": "STOP"}

        return FakeResponse()


class OrchestratorTests(unittest.IsolatedAsyncioTestCase):
    async def test_json_validation_triggers_retry(self):
        settings = DummySettings()
        client = FailingOnceClient()
        orchestrator = AIOrchestrator(
            classifier=UseCaseClassifier(),
            complexity_engine=TaskComplexityEngine(),
            cost_policy=CostPolicyEngine(settings.monthly_budget_usd),
            risk_validator=RiskComplianceValidator(),
            context_builder=ContextBuilder(settings),
            router=ModelRouter(settings),
            execution_layer=MultiModelExecutionLayerTestDouble(client),
            validation_layer=ValidationGuardrailLayer(),
            formatter=ResponseFormatter(),
            observability=ObservabilityLogger(),
            max_retries=2,
        )

        result = await orchestrator.handle(
            OrchestrationRequest(
                user_prompt="Return a JSON payload for this reasoning task.",
                preferred_output=OutputFormat.JSON,
            )
        )

        self.assertEqual(result.response.content, '{"status": "ok"}')
        self.assertEqual(result.response.trace.retry_count, 1)
        self.assertEqual(result.response.execution.provider, "gemini")
        self.assertFalse(result.response.execution.fallback_used)

    async def test_lightweight_route_uses_classification(self):
        settings = DummySettings()
        orchestrator = AIOrchestrator(
            classifier=UseCaseClassifier(),
            complexity_engine=TaskComplexityEngine(),
            cost_policy=CostPolicyEngine(settings.monthly_budget_usd),
            risk_validator=RiskComplianceValidator(),
            context_builder=ContextBuilder(settings),
            router=ModelRouter(settings),
            execution_layer=MultiModelExecutionLayerTestDouble(MockModelClient()),
            validation_layer=ValidationGuardrailLayer(),
            formatter=ResponseFormatter(),
            observability=ObservabilityLogger(),
            max_retries=2,
        )

        result = await orchestrator.handle(
            OrchestrationRequest(
                user_prompt="Summarize this note in two lines.",
                preferred_output=OutputFormat.MARKDOWN,
            )
        )

        self.assertEqual(result.response.trace.classification.task_type.value, "lightweight")
        self.assertEqual(result.response.execution.provider, "mock")
        self.assertTrue(result.response.execution.fallback_used)

    async def test_mock_fallback_surfaces_failure_reason(self):
        class AlwaysFailingClient:
            async def generate(self, plan, prompt, system_prompt):
                del plan, prompt, system_prompt
                raise RuntimeError("GOOGLE_API_KEY is missing or still set to the placeholder value.")

        settings = DummySettings()
        orchestrator = AIOrchestrator(
            classifier=UseCaseClassifier(),
            complexity_engine=TaskComplexityEngine(),
            cost_policy=CostPolicyEngine(settings.monthly_budget_usd),
            risk_validator=RiskComplianceValidator(),
            context_builder=ContextBuilder(settings),
            router=ModelRouter(settings),
            execution_layer=MultiModelExecutionLayerTestDouble(AlwaysFailingClient()),
            validation_layer=ValidationGuardrailLayer(),
            formatter=ResponseFormatter(),
            observability=ObservabilityLogger(),
            max_retries=2,
        )

        result = await orchestrator.handle(
            OrchestrationRequest(
                user_prompt="Write a Python function that validates menu upload payloads.",
                preferred_output=OutputFormat.MARKDOWN,
            )
        )

        self.assertEqual(result.response.execution.provider, "mock")
        self.assertTrue(result.response.execution.fallback_used)
        self.assertIn("placeholder value", result.response.execution.fallback_reason or "")

    async def test_gemini_client_falls_through_to_next_api_key_immediately(self):
        settings = Settings(
            GOOGLE_API_KEY="bad-key,good-key",
            KOMBEE_APP_NAME="test-app",
            KOMBEE_LOG_LEVEL="INFO",
        )
        client = GeminiKeyFallbackClient(settings, failing_keys={"bad-key"})

        result = await client.generate(
            ModelExecutionPlan(
                task_type=TaskType.REASONING,
                model_name="gemini-test",
                route_reason="test route",
                temperature=0.2,
                preferred_output=OutputFormat.MARKDOWN,
            ),
            prompt="test prompt",
            system_prompt="system prompt",
        )

        self.assertEqual(result.content, "real gemini response")
        self.assertEqual(result.execution.provider, "gemini")
        self.assertTrue(result.execution.fallback_used)
        self.assertIn("key[1] failed: bad-key rejected", result.execution.fallback_reason or "")
        self.assertEqual(result.token_usage["total_tokens"], 18)
        self.assertEqual(result.execution.raw_response_metadata["api_key_index"], 2)
        self.assertEqual(result.execution.raw_response_metadata["api_keys_configured"], 2)

    def test_settings_parse_comma_separated_api_keys(self):
        settings = Settings(
            GOOGLE_API_KEY="first-key, second-key , ,your_gemini_api_key,third-key",
            KOMBEE_APP_NAME="test-app",
            KOMBEE_LOG_LEVEL="INFO",
        )

        self.assertEqual(settings.google_api_keys, ["first-key", "second-key", "third-key"])

    async def test_observability_writes_detailed_log_file(self):
        settings = DummySettings()
        with tempfile.TemporaryDirectory() as temp_dir:
            log_dir = Path(temp_dir)
            logger = ObservabilityLogger(log_dir=log_dir, log_level="INFO")
            orchestrator = AIOrchestrator(
                classifier=UseCaseClassifier(),
                complexity_engine=TaskComplexityEngine(),
                cost_policy=CostPolicyEngine(settings.monthly_budget_usd),
                risk_validator=RiskComplianceValidator(),
                context_builder=ContextBuilder(settings),
                router=ModelRouter(settings),
                execution_layer=MultiModelExecutionLayerTestDouble(MockModelClient()),
                validation_layer=ValidationGuardrailLayer(),
                formatter=ResponseFormatter(),
                observability=logger,
                max_retries=2,
            )

            response = await orchestrator.handle(
                OrchestrationRequest(
                    user_prompt="Summarize the inventory status in markdown.",
                    preferred_output=OutputFormat.MARKDOWN,
                )
            )
            self.assertEqual(response.response.execution.provider, "mock")

            for handler in logger.logger.handlers:
                handler.flush()

            log_file = log_dir / "kombee-execution.log"
            self.assertTrue(log_file.exists())
            log_records = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            events = {record["event"] for record in log_records}
            self.assertIn("request_started", events)
            self.assertIn("attempt_completed", events)
            self.assertIn("request_completed", events)
            completed = next(record for record in log_records if record["event"] == "request_completed")
            self.assertEqual(completed["status"], "success")
            self.assertIn("token_usage", completed)
            self.assertIn("estimated_cost_usd", completed)

            for handler in list(logger.logger.handlers):
                handler.close()
                logger.logger.removeHandler(handler)


if __name__ == "__main__":
    unittest.main()

