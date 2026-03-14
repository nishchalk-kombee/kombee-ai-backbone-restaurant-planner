from __future__ import annotations

from backbone.classification import UseCaseClassifier
from backbone.context_builder import ContextBuilder
from backbone.formatter import ResponseFormatter
from backbone.models import MultiModelExecutionLayer
from backbone.observability import ObservabilityLogger
from backbone.policy import CostPolicyEngine, RiskComplianceValidator, TaskComplexityEngine
from backbone.routing import ModelRouter
from backbone.schemas import FormattedResponse, ModelExecutionPlan, OrchestrationRequest, OrchestrationResponse, OrchestrationTrace
from backbone.validation import ValidationGuardrailLayer


class AIOrchestrator:
    def __init__(
        self,
        classifier: UseCaseClassifier,
        complexity_engine: TaskComplexityEngine,
        cost_policy: CostPolicyEngine,
        risk_validator: RiskComplianceValidator,
        context_builder: ContextBuilder,
        router: ModelRouter,
        execution_layer: MultiModelExecutionLayer,
        validation_layer: ValidationGuardrailLayer,
        formatter: ResponseFormatter,
        observability: ObservabilityLogger,
        max_retries: int,
    ) -> None:
        self.classifier = classifier
        self.complexity_engine = complexity_engine
        self.cost_policy = cost_policy
        self.risk_validator = risk_validator
        self.context_builder = context_builder
        self.router = router
        self.execution_layer = execution_layer
        self.validation_layer = validation_layer
        self.formatter = formatter
        self.observability = observability
        self.max_retries = max_retries

    async def handle(self, request: OrchestrationRequest) -> OrchestrationResponse:
        classification = None
        complexity = None
        cost_decision = None
        risk_check = None
        context = None
        plan = None
        prompt = None
        last_errors: list[str] = []
        result = None
        stage = "classification"

        try:
            classification = self.classifier.classify(request.user_prompt)
            stage = "complexity"
            complexity = self.complexity_engine.evaluate(request.user_prompt, classification.task_type)
            stage = "cost_policy"
            cost_decision = self.cost_policy.evaluate(classification.task_type, complexity)
            stage = "risk_validation"
            risk_check = self.risk_validator.validate(request.user_prompt)
            stage = "context_build"
            context = self.context_builder.build(request.user_prompt)
            stage = "route_selection"
            plan = self.router.route(
                classification=classification,
                complexity=complexity,
                cost_decision=cost_decision,
                risk_check=risk_check,
                preferred_output=request.preferred_output,
            )

            stage = "prompt_build"
            prompt = self._build_prompt(request, context.snippets, plan)
            self.observability.log_request_started(
                request,
                classification=classification,
                complexity=complexity,
                cost_decision=cost_decision,
                risk_check=risk_check,
                plan=plan,
                context=context,
                prompt=prompt,
            )

            for attempt in range(self.max_retries + 1):
                stage = f"execution_attempt_{attempt + 1}"
                retry_prompt = prompt if attempt == 0 else self._build_retry_prompt(prompt, last_errors)
                result = await self.execution_layer.execute(plan, retry_prompt, self._system_prompt(request))
                stage = f"validation_attempt_{attempt + 1}"
                validation = self.validation_layer.validate(
                    prompt=request.user_prompt,
                    response=result.content,
                    preferred_output=request.preferred_output,
                    context_snippets=context.snippets,
                )
                self.observability.log_attempt(
                    request,
                    attempt_index=attempt,
                    max_retries=self.max_retries,
                    plan=plan,
                    result=result,
                    validation=validation,
                    prompt=retry_prompt,
                )
                if validation.is_valid:
                    trace = OrchestrationTrace(
                        classification=classification,
                        complexity=complexity,
                        cost_decision=cost_decision,
                        risk_check=risk_check,
                        route_plan=plan,
                        validation=validation,
                        context=context,
                        retry_count=attempt,
                    )
                    formatted = self.formatter.format(result, trace)
                    observability = self.observability.emit(request, formatted, outcome="success")
                    return OrchestrationResponse(response=formatted, observability=observability)
                last_errors = validation.errors

            assert result is not None
            failed_validation = self.validation_layer.invalid_result(last_errors)
            trace = OrchestrationTrace(
                classification=classification,
                complexity=complexity,
                cost_decision=cost_decision,
                risk_check=risk_check,
                route_plan=plan,
                validation=failed_validation,
                context=context,
                retry_count=self.max_retries,
            )
            formatted = FormattedResponse(
                content=result.content.strip(),
                model_used=result.model_name,
                token_usage=result.token_usage,
                cost_usd=result.estimated_cost_usd,
                execution=result.execution,
                trace=trace,
            )
            observability = self.observability.emit(request, formatted, outcome="failed_validation")
            return OrchestrationResponse(response=formatted, observability=observability)
        except Exception as exc:
            self.observability.log_exception(
                request,
                stage=stage,
                exc=exc,
                classification=classification,
                complexity=complexity,
                cost_decision=cost_decision,
                risk_check=risk_check,
                plan=plan,
                context=context,
                prompt=prompt,
                last_errors=last_errors,
            )
            raise

    def _system_prompt(self, request: OrchestrationRequest) -> str:
        return (
            "You are the central AI backbone for Kombee. "
            "Return grounded, reliable answers. "
            f"Preferred output mode: {request.preferred_output.value}. "
            "If you are unsure, state the limitation clearly."
        )

    def _build_prompt(
        self,
        request: OrchestrationRequest,
        context_snippets: list[str],
        plan: ModelExecutionPlan,
    ) -> str:
        context_block = "\n\n".join(context_snippets) if context_snippets else "No retrieved context provided."
        return (
            f"Execution plan: {plan.route_reason}\n"
            f"Task type: {plan.task_type.value}\n"
            f"Requested output: {request.preferred_output.value}\n"
            f"Retrieved context:\n{context_block}\n\n"
            f"User request:\n{request.user_prompt}"
        )

    def _build_retry_prompt(self, prompt: str, errors: list[str]) -> str:
        joined_errors = "\n".join(f"- {error}" for error in errors)
        return (
            f"{prompt}\n\n"
            "The previous answer failed validation. Fix the issues below and return only the corrected response.\n"
            f"{joined_errors}"
        )
