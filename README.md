# Kombee Generative AI Project

This repository now follows a `src/project` layout while preserving compatibility with the existing hackathon MVP modules.

It implements the two core deliverables discussed throughout this project:
- a reusable AI backbone for request routing, validation, retries, model execution, and observability
- a restaurant inventory planning assistant that proves the backbone works on a practical PostgreSQL-backed use case

## Hackathon Context

This project is built around the Kombee hackathon problem statement.

The target problem is not just building a chatbot. The actual objective is to build Kombee's internal AI infrastructure first, then demonstrate it with a domain workflow.

That means the project has two connected parts:
- `Phase 1 MVP`: Kombee AI Backbone Control Room
- `Restaurant Planner MVP`: a restaurant inventory planning assistant for a Zepto-style quick-commerce scenario

## MVP Scope

The MVP in this repository is the end-to-end combination of:
- an orchestration backbone that receives a task, classifies it, routes it, validates it, retries when needed, and logs execution
- a restaurant planning workflow where a user uploads or composes a menu, the system extracts dishes, checks stock and purchase history from PostgreSQL, predicts requirement quantities, and returns a structured purchase cart

The required restaurant output is aligned to the hackathon expectation:

| Ingredient | Available Stock | Predicted Required Quantity | Recommended Order Quantity |
|---|---:|---:|---:|

## What Is Implemented

### Backbone
- FastAPI API server
- task classification into `reasoning`, `coding`, and `lightweight`
- route selection based on task type and complexity
- Gemini execution with comma-separated API key failover
- validation guardrails for non-empty output, JSON shape, and basic tool-call / hallucination checks
- corrective retry loop
- response formatting
- structured observability logging to `.log` files
- interactive Phase 1 dashboard UI

### Restaurant Planner
- PostgreSQL-backed restaurant planning flow
- menu ingestion from text and uploaded `PDF` / `TXT`
- vegetarian-only menu planning data pipeline
- recipe-to-ingredient mapping
- FAISS-backed menu knowledge retrieval
- forecasting using live stock, recent order history, seasonal weighting, and recipe demand
- final ingredient reorder table
- interactive restaurant UI with menu builder, menu upload, summary tabs, and planning signals
- Python scripts to create schema and populate restaurant data

## Primary Structure

- `src/project/` is now the canonical source package.
- Existing `app/`, `backbone/`, and `restaurant/` modules remain as compatibility layers during the transition.
- The restaurant planner and orchestration backbone still run end-to-end.

## Repository Layout

```text
KombeeHackathon1/
├── src/project/                 # Canonical project package
│   ├── api/                     # FastAPI server and routes
│   ├── agents/                  # Agent wrappers and orchestration entrypoints
│   ├── config/                  # Settings and config loading
│   ├── data_loaders/            # PDF/document helpers
│   ├── llms/                    # LLM client adapters
│   ├── prompt_engineering/      # Prompt helpers and templates
│   ├── retrievers/              # Retrieval helpers
│   ├── telemetry/               # Logging helpers
│   ├── utils/                   # Shared helpers
│   └── vectordatabase/          # Vector database wrappers
├── app/                         # Compatibility UI layer and static assets
├── backbone/                    # Current runtime backbone implementation
├── restaurant/                  # Current runtime restaurant planner implementation
├── scripts/                     # Schema generation and data generation
├── tests/                       # Legacy + structured unit/integration/e2e tests
├── docs/                        # Core architecture and setup documentation
├── data/                        # Vector store and local data artifacts
└── logs/                        # Execution logs
```

## Key Entry Points

Canonical structure:
- `src/project/main.py`
- `src/project/api/server.py`
- `src/project/api/routes/inference.py`
- `src/project/api/routes/chat.py`
- `src/project/api/routes/ui.py`
- `src/project/config/settings.py`

Compatibility entrypoints that still work:
- `app/main.py`
- `backbone/api.py`
- `restaurant/api.py`

## Current Runtime Scope

- FastAPI API server
- Backbone orchestration flow
- Gemini execution and fallback logic
- Restaurant planner with PostgreSQL integration
- Interactive dashboards and menu builder UI
- persistent execution logging

## Technology Stack

### Backend
- Python 3.11+
- FastAPI
- Pydantic / Pydantic Settings
- Uvicorn

### AI / Orchestration
- LangChain
- Google Gemini
- multi-slot routing design with future extension points for other providers

### Retrieval / Search
- FAISS
- optional Chroma scaffolding in the canonical layout

### Database
- PostgreSQL for restaurant planning data

### Frontend
- server-rendered HTML with Jinja templates
- shared CSS/JS assets for the dashboard UIs

## Configuration

Create `.env` from `.env.example`.

Important variables:

```env
GOOGLE_API_KEY=your_primary_gemini_api_key,your_secondary_gemini_api_key
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/kombee_hackathon
KOMBEE_RESTAURANT_MENU_STORE_PATH=data/restaurant_menu_store
KOMBEE_ENABLE_RAG=true
```

Notes:
- Multiple Gemini API keys are supported in one env value, separated by commas.
- Keys are tried immediately in order with no polling delay.
- If all keys fail, the backbone falls back to local mock mode.
- Restaurant planning itself depends on PostgreSQL and does not create app-managed runtime demo data.

## Step-by-Step Run Guide

### 1. Open PowerShell in the project folder

```powershell
cd "E:\CE_79_Nishchal_Kansara\Python_Project\KombeeHackathon1"
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Create the environment file

```powershell
Copy-Item .env.example .env
```

### 5. Fill in `.env`

At minimum, set:

```env
GOOGLE_API_KEY=your_primary_key,your_secondary_key
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/kombee_hackathon
```

### 6. Create the restaurant schema

```powershell
python scripts\create_restaurant_schema.py
```

### 7. Generate restaurant data

Hackathon-scale dataset:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 50000 --orders-per-user 2000 --lookback-days 180 --reset
```

Smaller local dataset for faster setup:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 5000 --orders-per-user 250 --lookback-days 180 --reset
```

### 8. Start the application

Canonical entrypoint:

```powershell
uvicorn project.api.server:app --app-dir src --reload
```

Legacy compatibility entrypoint still works:

```powershell
uvicorn app.main:app --reload
```

## Application URLs

- Phase 1 dashboard: `http://127.0.0.1:8000/`
- Restaurant planner: `http://127.0.0.1:8000/restaurant`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Backbone Architecture

Phase 1 implements the central AI backbone required by the hackathon:
- API gateway
- use-case classification
- AI orchestrator core
- task complexity engine
- cost policy engine
- risk and compliance validator
- context builder
- model router
- multi-model execution layer
- validation and guardrail layer
- self-healing retry loop
- response formatter
- observability and cost logging

### Backbone Request Lifecycle

1. `POST /api/v1/orchestrate` receives a request.
2. `UseCaseClassifier` classifies it as `reasoning`, `coding`, or `lightweight`.
3. `TaskComplexityEngine` estimates request complexity.
4. `CostPolicyEngine` decides whether the request can take a premium route.
5. `RiskComplianceValidator` blocks risky prompts from taking an aggressive route.
6. `ContextBuilder` optionally attaches retrieved context.
7. `ModelRouter` selects the active model slot.
8. `MultiModelExecutionLayer` calls Gemini first and falls back to a local mock path if needed.
9. `ValidationGuardrailLayer` validates output shape and content.
10. The orchestrator retries with corrective feedback when validation fails.
11. `ResponseFormatter` produces the final payload.
12. `ObservabilityLogger` writes structured logs for usage, retries, and model selection.

### Model Routing

Current live route:
- `reasoning` -> reasoning slot
- `coding` -> coding slot
- `lightweight` -> lightweight slot

Planned extension points remain scaffolded in the codebase for:
- OpenAI reasoning models
- Anthropic coding models
- local model adapters
- additional vector stores and retrieval strategies

## Restaurant Planner Architecture

The restaurant planner demonstrates the backbone using a practical restaurant inventory use case.

### Restaurant Planning Flow

1. Load restaurant users, products, orders, and order details from PostgreSQL.
2. Accept menu text or an uploaded PDF/TXT file.
3. Extract dishes and serving counts from the menu.
4. Resolve ingredients through the recipe catalog.
5. Build and query a FAISS-backed menu knowledge store.
6. Pull live stock and order history for the selected restaurant user.
7. Predict required ingredient quantities using recipe demand, recent history, and seasonal weighting.
8. Return only ingredients that need to be reordered.
9. Optionally summarize the plan through the backbone.

### Restaurant UI Features
- visual menu builder
- sample menu presets
- PDF/TXT upload
- restaurant user selector
- planning window slider
- optional AI summary
- decision workspace tabs
- extracted dishes and planning signals
- final order cart table

## API Endpoints

### Backbone
- `POST /api/v1/orchestrate`
- `GET /health`

### Restaurant
- `GET /api/v1/restaurant/status`
- `GET /api/v1/restaurant/users`
- `POST /api/v1/restaurant/plan`
- `POST /api/v1/restaurant/plan/upload`

## Scripts

### Database and Data
- `scripts/create_restaurant_schema.py`
- `scripts/generate_restaurant_data.py`

## Logging and Observability

Execution logging is written into the `logs/` folder with `.log` extension.

Primary runtime log:
- `logs/kombee-execution.log`

Logged data includes:
- request start and completion
- success / retry / failure state
- provider and model used
- fallback usage and fallback reason
- token usage
- estimated cost
- validation results
- prompt and response previews
- route plan and execution metadata

## Sample Files

Useful local test asset:
- `food_menu.pdf`

This file can be uploaded directly from the restaurant planner page for menu ingestion testing.

## Testing

```powershell
python -m compileall src app backbone restaurant scripts tests
python -m unittest discover -s tests -v
```

The repository now includes:
- legacy runtime tests for backbone and restaurant logic
- unit tests under `tests/unit`
- integration tests under `tests/integration`
- e2e scaffolding under `tests/e2e`

## Docker and CI

Scaffolded project automation is included:
- `Dockerfile`
- `docker-compose.yml`
- `.github/workflows/ci.yml`
- `.github/workflows/deploy.yml`
- `Makefile`

These are now aligned with the `src/project` structure and can be extended for deployment later.

## Known Notes and Limitations

- The canonical structure is `src/project`, but the current runtime still depends on legacy `backbone/` and `restaurant/` implementations behind compatibility wrappers.
- Gemini mock mode is still used whenever API keys are missing or fail.
- Restaurant planning uses a controlled vegetarian-only catalog.
- The planner depends on PostgreSQL data already being created through the provided scripts.
- Several directories from the requested enterprise structure are scaffolded for future expansion and are not fully wired into runtime yet.

## Recommended Next Steps

- move more runtime logic from `backbone/` and `restaurant/` into `src/project`
- align all docs under `docs/` with the new PostgreSQL-backed runtime
- add richer prompt templates and reusable agent workflows
- extend vector store support beyond FAISS
- harden Docker and deployment assets for production-like runs

## Documentation

Additional docs already available in the repository:
- `DATABASE_GUIDE.md`
- `docs/phase1-architecture.md`
- `docs/restaurant-architecture.md`
- `docs/architecture.md`

## Notes

The project has been cleaned to keep the active MVP focused on the working backbone, PostgreSQL restaurant planner, core documentation, and the canonical `src/project` package. The current runtime implementation is still centered on the existing hackathon MVP modules while `src/project` remains the main organization layer.

