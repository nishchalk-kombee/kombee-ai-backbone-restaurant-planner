# Architecture Documentation

This document is the architecture deliverable for the Kombee hackathon MVP.

It explains the current implementation in four required areas:
- Backbone architecture
- Model routing strategy
- Guardrails implementation
- RAG design

The project is intentionally split into two connected layers:
- `Phase 1 MVP`: Kombee AI Backbone Control Room
- `Restaurant MVP`: Restaurant Inventory Planner

The backbone is the reusable internal AI platform.
The restaurant planner is the proof-of-value application built on top of that platform.

## 1. Backbone Architecture

### 1.1 Purpose

The backbone exists to standardize how AI requests are handled inside Kombee.
Instead of calling an LLM directly from each feature, the backbone creates a common execution path that can:
- classify the task
- decide routing
- apply cost and risk checks
- optionally attach retrieved context
- execute the selected model path
- validate the output
- retry when validation fails
- format the final response
- log everything for observability

This makes the platform reusable for future Kombee AI products, not just the restaurant use case.

### 1.2 Main Runtime Components

The current runtime backbone is centered around the following modules:
- `backbone/classification.py`
- `backbone/policy.py`
- `backbone/context_builder.py`
- `backbone/routing.py`
- `backbone/models.py`
- `backbone/validation.py`
- `backbone/formatter.py`
- `backbone/observability.py`
- `backbone/orchestrator.py`

The API server exposes the backbone through FastAPI and mounts the UI and REST routes through:
- `src/project/api/server.py`

### 1.3 Request Lifecycle

The backbone request lifecycle is orchestrated inside `AIOrchestrator` in `backbone/orchestrator.py`.

The lifecycle is:

1. `API entry`
A request enters through `POST /api/v1/orchestrate`.

2. `Classification`
`UseCaseClassifier` classifies the request into one of three task types:
- `reasoning`
- `coding`
- `lightweight`

3. `Complexity assessment`
`TaskComplexityEngine` estimates whether the task is low, medium, or high complexity.

4. `Cost policy`
`CostPolicyEngine` decides whether the request can use a premium path.

5. `Risk validation`
`RiskComplianceValidator` checks whether the prompt contains risky or sensitive terms that require a safer route.

6. `Context building`
`ContextBuilder` optionally retrieves RAG context if retrieval is enabled and a vector store is available.

7. `Route selection`
`ModelRouter` selects the execution plan based on task type, complexity, cost policy, and risk state.

8. `Model execution`
`MultiModelExecutionLayer` calls the selected model provider.
In the current MVP, Gemini is the active live provider.

9. `Validation`
`ValidationGuardrailLayer` checks whether the generated output satisfies structural and safety expectations.

10. `Retry loop`
If validation fails, the orchestrator builds a corrective retry prompt and re-executes.
This is a self-healing loop rather than a blind retry.

11. `Formatting`
`ResponseFormatter` packages the final result into a stable API response shape.

12. `Observability`
`ObservabilityLogger` records request start, attempts, validation status, retries, tokens, cost estimates, fallback state, and final completion or exception.

### 1.4 Backbone Flow Diagram

The implemented logical flow is:

`Client Request`
-> `FastAPI API Gateway`
-> `UseCaseClassifier`
-> `TaskComplexityEngine`
-> `CostPolicyEngine`
-> `RiskComplianceValidator`
-> `ContextBuilder`
-> `ModelRouter`
-> `MultiModelExecutionLayer`
-> `ValidationGuardrailLayer`
-> `Retry if needed`
-> `ResponseFormatter`
-> `ObservabilityLogger`
-> `Client Response`

### 1.5 Why This Architecture Matters

This architecture matters because it separates AI infrastructure responsibilities into explicit layers.
That has three benefits:

1. `Reusability`
Future Kombee AI products can use the same backbone without re-implementing routing and validation.

2. `Reliability`
The system does not trust the first LLM response automatically. It validates and retries when required.

3. `Observability`
The system behaves like an engineering platform, not a black-box chatbot, because execution metadata is visible in logs and the frontend.

## 2. Model Routing Strategy

### 2.1 Routing Objective

The routing strategy decides which model path should handle a given request.
The goal is not just to pick a model blindly, but to choose a path that is appropriate for:
- task type
- task complexity
- cost sensitivity
- risk level

### 2.2 Task Classification Strategy

The first part of routing is task classification.
The current classifier is heuristic-based and lightweight.

It looks for prompt keywords and maps the request to:
- `coding`: keywords like `python`, `bug`, `code`, `debug`, `function`, `compile`
- `reasoning`: keywords like `strategy`, `plan`, `analyze`, `design`, `architecture`, `tradeoff`
- `lightweight`: default class when the prompt is simpler or does not match the other categories

This design is simple but fast, deterministic, and easy to explain during the hackathon.
It also creates a clean contract for later replacement with a learned or model-assisted classifier.

### 2.3 Complexity Strategy

After classification, the system estimates complexity.
The current implementation uses:
- prompt length
- a bonus for `reasoning` and `coding` tasks

The result is mapped to:
- `low`
- `medium`
- `high`

This gives the router a cheap but useful estimate of how much reasoning or structure the request is likely to need.

### 2.4 Cost Strategy

The cost policy translates classification and complexity into a route affordability decision.

The current rule is:
- lightweight tasks should not consume a premium route
- low-complexity requests should avoid unnecessary premium execution
- reasoning and coding tasks can take premium path when their complexity is not low

This gives the backbone a basic budget-awareness layer.
Even though the current hackathon system is not implementing full production billing logic, the architecture already reflects cost-conscious routing.

### 2.5 Risk Strategy

Risk affects routing before execution.
If the prompt contains blocked or sensitive terms, the router does not keep the original aggressive route.
Instead, it forces a safe lightweight route.

In the current implementation, the risk validator checks for sensitive terms like:
- `password`
- `secret key`
- `credit card`

If risk is detected:
- routing is forced to the lightweight model
- temperature is reduced
- the route reason indicates that the risk policy triggered the safe path

This is important because routing is not only about performance, but also about safe execution behavior.

### 2.6 Final Route Decision

The final route selection in `ModelRouter` follows this sequence:

1. If risk check fails, force lightweight safe route.
2. Otherwise map task type to model slot:
- `coding` -> coding model
- `reasoning` -> reasoning model
- `lightweight` -> lightweight model
3. If the cost policy says premium path is not allowed and the task is not lightweight, downgrade to the lightweight model.
4. Set temperature based on task type:
- `coding` uses lower temperature for more controlled output
- other tasks use a slightly more flexible temperature

### 2.7 Execution Provider Strategy

The selected route is then executed by the model layer.
The current live provider is Gemini.

However, the architecture still demonstrates multi-model thinking because:
- there are distinct reasoning, coding, and lightweight slots
- provider selection is separated from task classification
- extension points exist for future providers

The current implementation also supports comma-separated Gemini API keys.
That means:
- key 1 is tried first
- if it fails, key 2 is used immediately
- then key 3, and so on
- if all keys fail, the system falls back to mock mode

This creates a practical failover strategy without adding latency from polling or external recovery steps.

### 2.8 Why The Routing Strategy Is Good For The Hackathon

This routing strategy is strong for the hackathon because it proves:
- the system is not a single hardcoded LLM call
- routing decisions are explainable
- reliability and cost-awareness are part of the platform design
- the architecture is reusable for future Kombee AI use cases

## 3. Guardrails Implementation

### 3.1 Guardrails Objective

Guardrails exist to make AI responses usable, safe, and consistent.

In this project, guardrails are implemented in two layers:
- `pre-execution guardrails`
- `post-execution validation guardrails`

### 3.2 Pre-Execution Guardrails

The pre-execution guardrail is the risk validator.
Before the model is called, the system checks whether the prompt contains sensitive patterns.
If it does, the request is downgraded to a safer route.

This prevents unsafe prompts from taking the normal premium route without review.

### 3.3 Post-Execution Guardrails

The main guardrails are implemented in `ValidationGuardrailLayer`.
After generation, the response is validated against several checks.

The checks currently include:
- `non_empty`
The model response cannot be blank.

- `format_guard`
The response must align with the requested output mode.

- `hallucination_guard`
If context grounding is expected, the response must reflect retrieved context rather than ignore it.

- `tool_call_guard`
Tool call tags such as `<tool_call>` are not allowed in the final output.

- `json_validator`
If JSON output is requested, the response must parse as valid JSON.

- `code_compile_check`
If the model returns fenced Python code, the generated code is compiled in-memory to catch syntax errors before accepting the result.

### 3.4 Corrective Retry Loop

The most important part of the guardrail design is that validation failure does not immediately terminate the request.
Instead, the backbone uses a corrective retry strategy.

The retry process is:
1. capture validation errors
2. build a new prompt that includes the original prompt plus the failure reasons
3. ask the model to return only the corrected output
4. validate again

This is stronger than a naive retry because the retry is informed by the previous failure.

Examples of failures that trigger retry:
- invalid JSON
- empty output
- non-compiling Python code
- output that does not follow the expected structure

### 3.5 Retry Exhaustion Behavior

If the response still fails after the configured retry budget is exhausted, the system returns a failed-validation result instead of pretending success.
That means the platform remains honest about the quality state of the output.

### 3.6 Observability Around Guardrails

Every attempt is logged.
That means the system records:
- whether validation passed
- what checks were run
- what errors occurred
- whether a retry happened
- which model and provider were used

This is a major strength because guardrails are visible and auditable, not hidden.

### 3.7 Why The Guardrail Design Matters

This matters because it moves the system from simple generation toward controlled orchestration.
For a hackathon, that demonstrates engineering maturity.
For a real product, it improves reliability and trust.

## 4. RAG Design

### 4.1 RAG Objective

RAG in this project exists for two reasons:
- to make the backbone retrieval-ready as a reusable platform
- to support the restaurant planner with menu knowledge retrieval

So the RAG design is split into:
- `generic backbone retrieval readiness`
- `restaurant-specific retrieval implementation`

### 4.2 Backbone RAG Design

The backbone RAG entrypoint is `ContextBuilder`.

Its behavior is:
- if RAG is disabled, return no context
- if RAG is enabled but the vector store does not exist, return an informative note instead of failing
- if the vector store exists, load it and perform similarity search

This design makes RAG optional but supported.
That is important because the backbone should stay reusable even when retrieval is not configured for every use case.

The current configurable vector providers are:
- `faiss`
- `chroma`

The backbone currently retrieves the top matching context snippets and injects them into the prompt.
If retrieval is expected and the response ignores the context, the validation layer can flag grounding issues.

### 4.3 Restaurant RAG Design

The restaurant workflow uses RAG more concretely.

The main retrieval module is `restaurant/vectorstore.py`.
The flow is:

1. Parse the menu into dishes and servings.
2. Build a document for each dish containing:
- dish name
- serving count
- ingredient list with per-serving quantities
3. Convert those documents into embeddings.
4. Store them in FAISS.
5. Retrieve the most relevant snippets for the current menu query.

These retrieved snippets become part of the restaurant response and can also support explanation or summarization.

### 4.4 Why The Restaurant RAG Design Is Useful

The restaurant planner needs more than raw structured rows.
It also needs contextual dish knowledge.
The retrieved snippets help bridge the gap between:
- raw dish extraction
- ingredient planning
- explainable menu understanding

This makes the planner more interpretable and keeps the project aligned with the hackathon expectation to use RAG meaningfully.

### 4.5 Embedding Strategy

The current implementation uses deterministic hash embeddings for the restaurant planner.
This was a pragmatic hackathon choice because it provides:
- deterministic behavior
- local reproducibility
- no external embedding dependency requirement

That makes the RAG flow testable and portable during the hackathon.

### 4.6 Vector Store Lifecycle

The current restaurant vector workflow is deliberately simple:
- build dish documents from the current menu
- create a fresh FAISS store
- retrieve relevant snippets immediately

This works well for the MVP because the menu changes per planning session, and the objective is to retrieve context for that active planning task.

### 4.7 How RAG Fits The Full System

RAG is not isolated.
It supports both platform readiness and application value.

In the backbone:
- RAG makes the orchestration layer context-aware and reusable.

In the restaurant planner:
- RAG enriches the planning workflow with menu knowledge and retrieval-based context.

This dual use is important because it shows the backbone is not tied to one application, while still delivering practical value in the restaurant MVP.

## 5. Conclusion

The architecture of this project is intentionally platform-first.

The backbone architecture gives Kombee a reusable AI execution layer with classification, routing, guardrails, retries, formatting, and observability.

The routing strategy is explainable and provider-aware, even though Gemini is the active live provider in the current MVP.

The guardrails make the system reliable and auditable rather than trusting raw model output.

The RAG design keeps the backbone reusable while also giving the restaurant planner meaningful contextual retrieval.

Together, these design decisions satisfy the hackathon goal of building a useful AI backbone and demonstrating it through a practical restaurant inventory planning workflow.
