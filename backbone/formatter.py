from backbone.schemas import FormattedResponse, ModelExecutionResult, OrchestrationTrace


class ResponseFormatter:
    def format(self, result: ModelExecutionResult, trace: OrchestrationTrace) -> FormattedResponse:
        return FormattedResponse(
            content=result.content.strip(),
            model_used=result.model_name,
            token_usage=result.token_usage,
            cost_usd=result.estimated_cost_usd,
            execution=result.execution,
            trace=trace,
        )
