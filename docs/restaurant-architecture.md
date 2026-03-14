# Restaurant Planner Architecture

## Goal

Restaurant Planner demonstrates the Kombee backbone with a practical restaurant inventory planning assistant.

## Flow

1. Seed a demo database with users, products, orders, and order details.
2. Accept menu text or an uploaded PDF.
3. Extract dishes and serving counts from the menu.
4. Resolve ingredients through the recipe catalog.
5. Build a FAISS-backed menu knowledge store and retrieve the most relevant dish snippets.
6. Pull current stock and recent order history for the selected restaurant user.
7. Predict required ingredient quantities using:
   - recipe baseline demand
   - recent 30-day history
   - same-month seasonal history
   - ingredient reuse across dishes
   - ingredient seasonal factor
8. Return only ingredients that need to be reordered.
9. Optionally summarize the plan through the Phase 1 backbone.

## Main Modules

- `restaurant/database.py`: schema management and demo data seeding
- `restaurant/ingestion.py`: menu text and PDF parsing
- `restaurant/constants.py`: recipe catalog and seasonal factors
- `restaurant/vectorstore.py`: deterministic embeddings and FAISS retrieval
- `restaurant/service.py`: planning orchestration and final recommendation logic
- `restaurant/api.py`: FastAPI endpoints

## Endpoints

- `POST /api/v1/restaurant/seed`
- `GET /api/v1/restaurant/users`
- `POST /api/v1/restaurant/plan`
- `POST /api/v1/restaurant/plan/upload`

## Practical Notes

- The current MVP uses SQLite for local speed and portability.
- The planning response is deterministic and testable even if Gemini is unavailable.
- The optional backbone summary still goes through the Phase 1 orchestration layer, so the two phases stay connected.
