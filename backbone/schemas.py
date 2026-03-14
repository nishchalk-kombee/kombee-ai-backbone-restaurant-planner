from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    REASONING = "reasoning"
    CODING = "coding"
    LIGHTWEIGHT = "lightweight"


class OutputFormat(str, Enum):
    TEXT = "text"
    JSON = "json"
    MARKDOWN = "markdown"


class TaskClassification(BaseModel):
    task_type: TaskType
    confidence: float
    rationale: str


class ComplexityAssessment(BaseModel):
    score: float
    label: str


class CostDecision(BaseModel):
    approved: bool
    policy_name: str
    estimated_budget_remaining_usd: float
    use_premium_path: bool


class RiskCheck(BaseModel):
    approved: bool
    issues: list[str] = Field(default_factory=list)


class RetrievedContext(BaseModel):
    enabled: bool
    snippets: list[str] = Field(default_factory=list)
    source: str
    note: str | None = None


class ModelExecutionPlan(BaseModel):
    task_type: TaskType
    model_name: str
    route_reason: str
    temperature: float
    preferred_output: OutputFormat


class ValidationResult(BaseModel):
    is_valid: bool
    errors: list[str] = Field(default_factory=list)
    checks_run: list[str] = Field(default_factory=list)


class ExecutionMetadata(BaseModel):
    provider: str
    fallback_used: bool = False
    fallback_reason: str | None = None
    finish_reason: str | None = None
    raw_response_metadata: dict[str, Any] = Field(default_factory=dict)


class ModelExecutionResult(BaseModel):
    content: str
    model_name: str
    token_usage: dict[str, int]
    estimated_cost_usd: float
    execution: ExecutionMetadata


class OrchestrationTrace(BaseModel):
    classification: TaskClassification
    complexity: ComplexityAssessment
    cost_decision: CostDecision
    risk_check: RiskCheck
    route_plan: ModelExecutionPlan
    validation: ValidationResult
    context: RetrievedContext
    retry_count: int


class FormattedResponse(BaseModel):
    content: str
    model_used: str
    token_usage: dict[str, int]
    cost_usd: float
    execution: ExecutionMetadata
    trace: OrchestrationTrace


class ObservabilityRecord(BaseModel):
    request_id: str
    task_type: TaskType
    model_used: str
    provider: str
    fallback_used: bool
    fallback_reason: str | None = None
    retries: int
    total_tokens: int
    estimated_cost_usd: float
    timestamp_utc: datetime


class OrchestrationRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid4()))
    user_prompt: str
    preferred_output: OutputFormat = OutputFormat.MARKDOWN


class OrchestrationResponse(BaseModel):
    response: FormattedResponse
    observability: ObservabilityRecord
