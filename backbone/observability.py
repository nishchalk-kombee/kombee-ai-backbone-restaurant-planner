from __future__ import annotations

import json
import logging
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backbone.schemas import FormattedResponse, ObservabilityRecord, OrchestrationRequest


class ObservabilityLogger:
    def __init__(self, log_dir: Path | str = Path("logs"), log_level: str = "INFO") -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.log_dir / "kombee-execution.log"
        logger_name = f"kombee_backbone.{abs(hash(str(self.log_path.resolve())))}"
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
        self.logger.propagate = False
        self._ensure_handlers()

    def _ensure_handlers(self) -> None:
        resolved_path = self.log_path.resolve()
        has_file_handler = any(
            isinstance(handler, logging.FileHandler)
            and Path(getattr(handler, "baseFilename", "")).resolve() == resolved_path
            for handler in self.logger.handlers
        )
        if not has_file_handler:
            file_handler = logging.FileHandler(self.log_path, encoding="utf-8")
            file_handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(file_handler)

        has_stream_handler = any(
            isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler)
            for handler in self.logger.handlers
        )
        if not has_stream_handler:
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(stream_handler)

    def log_request_started(
        self,
        request: OrchestrationRequest,
        *,
        classification: Any,
        complexity: Any,
        cost_decision: Any,
        risk_check: Any,
        plan: Any,
        context: Any,
        prompt: str,
    ) -> None:
        self._emit_event(
            "request_started",
            {
                "status": "in_progress",
                "request_id": request.request_id,
                "preferred_output": request.preferred_output.value,
                "user_prompt": request.user_prompt,
                "user_prompt_chars": len(request.user_prompt),
                "compiled_prompt_preview": self._preview(prompt),
                "classification": self._dump_model(classification),
                "complexity": self._dump_model(complexity),
                "cost_decision": self._dump_model(cost_decision),
                "risk_check": self._dump_model(risk_check),
                "route_plan": self._dump_model(plan),
                "context": self._dump_model(context),
            },
        )

    def log_attempt(
        self,
        request: OrchestrationRequest,
        *,
        attempt_index: int,
        max_retries: int,
        plan: Any,
        result: Any,
        validation: Any,
        prompt: str,
    ) -> None:
        status = "success" if validation.is_valid else ("retrying" if attempt_index < max_retries else "failed")
        self._emit_event(
            "attempt_completed",
            {
                "status": status,
                "request_id": request.request_id,
                "attempt_number": attempt_index + 1,
                "max_attempts": max_retries + 1,
                "route_plan": self._dump_model(plan),
                "provider": result.execution.provider,
                "model_used": result.model_name,
                "fallback_used": result.execution.fallback_used,
                "fallback_reason": result.execution.fallback_reason,
                "finish_reason": result.execution.finish_reason,
                "token_usage": result.token_usage,
                "estimated_cost_usd": result.estimated_cost_usd,
                "validation_passed": validation.is_valid,
                "validation_errors": list(validation.errors),
                "validation_checks": list(validation.checks_run),
                "raw_response_metadata": dict(result.execution.raw_response_metadata),
                "compiled_prompt_preview": self._preview(prompt),
                "response_preview": self._preview(result.content),
                "response_chars": len(result.content),
            },
        )

    def emit(self, request: OrchestrationRequest, response: FormattedResponse, outcome: str = "success") -> ObservabilityRecord:
        record = ObservabilityRecord(
            request_id=request.request_id,
            task_type=response.trace.classification.task_type,
            model_used=response.model_used,
            provider=response.execution.provider,
            fallback_used=response.execution.fallback_used,
            fallback_reason=response.execution.fallback_reason,
            retries=response.trace.retry_count,
            total_tokens=response.token_usage.get("total_tokens", 0),
            estimated_cost_usd=response.cost_usd,
            timestamp_utc=datetime.now(timezone.utc),
        )
        self._emit_event(
            "request_completed",
            {
                "status": outcome,
                "request_id": request.request_id,
                "preferred_output": request.preferred_output.value,
                "user_prompt": request.user_prompt,
                "model_used": response.model_used,
                "provider": response.execution.provider,
                "fallback_used": response.execution.fallback_used,
                "fallback_reason": response.execution.fallback_reason,
                "finish_reason": response.execution.finish_reason,
                "retry_count": response.trace.retry_count,
                "token_usage": response.token_usage,
                "estimated_cost_usd": response.cost_usd,
                "classification": self._dump_model(response.trace.classification),
                "complexity": self._dump_model(response.trace.complexity),
                "cost_decision": self._dump_model(response.trace.cost_decision),
                "risk_check": self._dump_model(response.trace.risk_check),
                "route_plan": self._dump_model(response.trace.route_plan),
                "validation": self._dump_model(response.trace.validation),
                "context": self._dump_model(response.trace.context),
                "raw_response_metadata": dict(response.execution.raw_response_metadata),
                "response_preview": self._preview(response.content),
                "response_chars": len(response.content),
            },
        )
        return record

    def log_exception(
        self,
        request: OrchestrationRequest,
        *,
        stage: str,
        exc: Exception,
        classification: Any = None,
        complexity: Any = None,
        cost_decision: Any = None,
        risk_check: Any = None,
        plan: Any = None,
        context: Any = None,
        prompt: str | None = None,
        last_errors: list[str] | None = None,
    ) -> None:
        self._emit_event(
            "request_failed",
            {
                "status": "error",
                "request_id": request.request_id,
                "preferred_output": request.preferred_output.value,
                "user_prompt": request.user_prompt,
                "stage": stage,
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "traceback": traceback.format_exc(),
                "classification": self._dump_model(classification),
                "complexity": self._dump_model(complexity),
                "cost_decision": self._dump_model(cost_decision),
                "risk_check": self._dump_model(risk_check),
                "route_plan": self._dump_model(plan),
                "context": self._dump_model(context),
                "compiled_prompt_preview": self._preview(prompt or ""),
                "last_validation_errors": list(last_errors or []),
            },
            level="error",
        )

    def _emit_event(self, event: str, payload: dict[str, Any], level: str = "info") -> None:
        record = {
            "event": event,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **payload,
        }
        message = json.dumps(record, default=str)
        log_method = getattr(self.logger, level, self.logger.info)
        log_method(message)

    def _dump_model(self, value: Any) -> Any:
        if value is None:
            return None
        if hasattr(value, "model_dump"):
            return value.model_dump(mode="json")
        return value

    def _preview(self, text: str, limit: int = 1800) -> str:
        if len(text) <= limit:
            return text
        return f"{text[:limit]}...[truncated {len(text) - limit} chars]"
