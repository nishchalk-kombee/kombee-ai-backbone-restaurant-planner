from backbone.config import Settings
from backbone.schemas import (
    ComplexityAssessment,
    CostDecision,
    ModelExecutionPlan,
    OutputFormat,
    RiskCheck,
    TaskClassification,
    TaskType,
)


class ModelRouter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def route(
        self,
        classification: TaskClassification,
        complexity: ComplexityAssessment,
        cost_decision: CostDecision,
        risk_check: RiskCheck,
        preferred_output: OutputFormat,
    ) -> ModelExecutionPlan:
        if not risk_check.approved:
            return ModelExecutionPlan(
                task_type=classification.task_type,
                model_name=self.settings.lightweight_model,
                route_reason="Risk policy triggered safe lightweight route.",
                temperature=0.0,
                preferred_output=preferred_output,
            )

        if classification.task_type == TaskType.CODING:
            model_name = self.settings.coding_model
        elif classification.task_type == TaskType.REASONING:
            model_name = self.settings.reasoning_model
        else:
            model_name = self.settings.lightweight_model

        if not cost_decision.use_premium_path and classification.task_type != TaskType.LIGHTWEIGHT:
            model_name = self.settings.lightweight_model

        return ModelExecutionPlan(
            task_type=classification.task_type,
            model_name=model_name,
            route_reason=(
                f"Task={classification.task_type.value}, complexity={complexity.label}, "
                f"premium_path={cost_decision.use_premium_path}"
            ),
            temperature=0.1 if classification.task_type == TaskType.CODING else 0.2,
            preferred_output=preferred_output,
        )
