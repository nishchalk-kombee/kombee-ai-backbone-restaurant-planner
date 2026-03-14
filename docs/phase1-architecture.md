# Phase 1 Architecture

## Goal

Phase 1 implements the central AI backbone required by the hackathon:

- API gateway
- Use-case classification
- AI orchestrator core
- Task complexity engine
- Cost policy engine
- Risk and compliance validator
- Context builder
- Model router
- Multi-model execution layer
- Validation and guardrail layer
- Self-healing retry loop
- Response formatter
- Observability and cost logging

## Request Lifecycle

1. `POST /api/v1/orchestrate` receives a request.
2. `UseCaseClassifier` classifies it as `reasoning`, `coding`, or `lightweight`.
3. `TaskComplexityEngine` estimates request complexity.
4. `CostPolicyEngine` decides whether the request can take a premium route.
5. `RiskComplianceValidator` blocks risky prompts from taking an aggressive route.
6. `ContextBuilder` optionally attaches retrieved RAG context.
7. `ModelRouter` selects the active model slot.
8. `MultiModelExecutionLayer` calls Gemini first and falls back to a local mock path if the API is unavailable.
9. `ValidationGuardrailLayer` checks output shape, JSON validity, code compilability, and simple hallucination/tool-call rules.
10. The orchestrator retries with corrective feedback up to two times.
11. `ResponseFormatter` produces the final payload.
12. `ObservabilityLogger` emits structured logs for usage, retries, and model selection.

## Model Routing

Current live route:

- `reasoning` -> Gemini reasoning slot
- `coding` -> Gemini coding slot
- `lightweight` -> Gemini lightweight slot

Required future extension points are left in code comments for:

- OpenAI reasoning models
- Anthropic coding models
- Lighter Gemini models

## RAG Readiness

Phase 1 keeps RAG optional but supported:

- Enable it with `KOMBEE_ENABLE_RAG=true`
- Choose `faiss` or `chroma`
- Populate the vector store in Restaurant Planner during menu ingestion

This keeps the backbone reusable now while leaving the restaurant assistant integration clean for the next phase.
