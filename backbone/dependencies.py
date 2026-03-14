from functools import lru_cache

from backbone.classification import UseCaseClassifier
from backbone.config import get_settings
from backbone.context_builder import ContextBuilder
from backbone.formatter import ResponseFormatter
from backbone.models import GeminiModelClient, MockModelClient, MultiModelExecutionLayer
from backbone.observability import ObservabilityLogger
from backbone.orchestrator import AIOrchestrator
from backbone.policy import CostPolicyEngine, RiskComplianceValidator, TaskComplexityEngine
from backbone.routing import ModelRouter
from backbone.validation import ValidationGuardrailLayer


@lru_cache(maxsize=1)
def get_orchestrator() -> AIOrchestrator:
    settings = get_settings()
    execution_layer = MultiModelExecutionLayer(
        default_client=GeminiModelClient(settings),
        fallback_client=MockModelClient(),
    )

    return AIOrchestrator(
        classifier=UseCaseClassifier(),
        complexity_engine=TaskComplexityEngine(),
        cost_policy=CostPolicyEngine(settings.monthly_budget_usd),
        risk_validator=RiskComplianceValidator(),
        context_builder=ContextBuilder(settings),
        router=ModelRouter(settings),
        execution_layer=execution_layer,
        validation_layer=ValidationGuardrailLayer(),
        formatter=ResponseFormatter(),
        observability=ObservabilityLogger(log_level=settings.log_level),
        max_retries=settings.max_retries,
    )
