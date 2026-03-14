from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Protocol
from uuid import uuid4

from backbone.orchestrator import AIOrchestrator
from backbone.schemas import OrchestrationRequest, OutputFormat
from restaurant.constants import RECIPES, seasonal_factor_for
from restaurant.ingestion import MenuIngestionService
from restaurant.observability import RestaurantExecutionLogger
from restaurant.schemas import DatabaseStatus, InventoryPlanRow, MenuDish, RestaurantPlanResponse, RestaurantUser
from restaurant.vectorstore import MenuKnowledgeBase


class RestaurantRepository(Protocol):
    def get_status(self) -> DatabaseStatus:
        ...

    def list_users(self) -> list[RestaurantUser]:
        ...

    def fetch_inventory_and_history(
        self,
        user_id: int,
        ingredient_names: list[str],
        lookback_days: int = 180,
    ) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
        ...


class RestaurantInventoryPlanner:
    def __init__(
        self,
        db: RestaurantRepository,
        knowledge_base: MenuKnowledgeBase,
        ingestion: MenuIngestionService,
        orchestrator: AIOrchestrator | None = None,
        observability: RestaurantExecutionLogger | None = None,
    ) -> None:
        self.db = db
        self.knowledge_base = knowledge_base
        self.ingestion = ingestion
        self.orchestrator = orchestrator
        self.observability = observability

    def get_status(self) -> DatabaseStatus:
        return self.db.get_status()

    def list_users(self) -> list[RestaurantUser]:
        return self.db.list_users()

    async def plan(
        self,
        user_id: int,
        planning_days: int,
        include_summary: bool,
        menu_text: str | None = None,
        file_bytes: bytes | None = None,
        filename: str | None = None,
    ) -> RestaurantPlanResponse:
        request_id = str(uuid4())
        stage = "status_check"
        self._log_started(
            request_id=request_id,
            user_id=user_id,
            planning_days=planning_days,
            include_summary=include_summary,
            menu_text=menu_text,
            filename=filename,
        )

        try:
            status = self.db.get_status()
            if not status.connected:
                raise ValueError(status.message or "PostgreSQL is not reachable for the restaurant planner.")
            if not status.schema_ready or status.orders == 0:
                raise ValueError(
                    status.message
                    or "Restaurant planner data is empty. Run scripts/create_restaurant_schema.py and scripts/generate_restaurant_data.py first."
                )

            stage = "menu_ingestion"
            raw_menu_text = self.ingestion.extract_menu_text(menu_text=menu_text, file_bytes=file_bytes, filename=filename)
            dishes = self.ingestion.parse_dishes(raw_menu_text)

            stage = "retrieval"
            retrieval_snippets = self.knowledge_base.ingest_and_retrieve(dishes)
            recipe_baselines, ingredient_usage = self._aggregate_requirements(dishes)
            inventory, history = self.db.fetch_inventory_and_history(user_id, list(recipe_baselines.keys()))

            stage = "planning"
            rows = self._build_rows(recipe_baselines, ingredient_usage, inventory, history, planning_days)
            summary = await self._generate_summary(dishes, rows, include_summary)

            response = RestaurantPlanResponse(
                user_id=user_id,
                planning_days=planning_days,
                raw_menu_text=raw_menu_text,
                extracted_menu=dishes,
                rows=rows,
                retrieval_snippets=retrieval_snippets,
                backbone_summary=summary,
                totals={
                    "dishes_detected": len(dishes),
                    "ingredients_to_order": len(rows),
                    "total_recommended_quantity": round(sum(row.recommended_order_quantity for row in rows), 2),
                },
                generated_at=datetime.now(),
            )
            self._log_completed(request_id=request_id, response=response)
            return response
        except Exception as exc:
            self._log_failed(
                request_id=request_id,
                user_id=user_id,
                planning_days=planning_days,
                stage=stage,
                exc=exc,
                menu_text=menu_text,
                filename=filename,
            )
            raise

    def _aggregate_requirements(self, dishes: list[MenuDish]) -> tuple[dict[str, float], dict[str, int]]:
        requirements: defaultdict[str, float] = defaultdict(float)
        ingredient_usage: defaultdict[str, int] = defaultdict(int)

        for dish in dishes:
            for item in RECIPES[dish.dish_name]:
                ingredient_name = str(item["ingredient"])
                qty_per_serving = float(item["qty_per_serving"])
                requirements[ingredient_name] += qty_per_serving * dish.servings
                ingredient_usage[ingredient_name] += 1

        return dict(requirements), dict(ingredient_usage)

    def _build_rows(
        self,
        recipe_baselines: dict[str, float],
        ingredient_usage: dict[str, int],
        inventory: dict[str, dict[str, Any]],
        history: dict[str, list[dict[str, Any]]],
        planning_days: int,
    ) -> list[InventoryPlanRow]:
        now = datetime.now()
        recent_cutoff = now - timedelta(days=30)
        rows: list[InventoryPlanRow] = []

        for ingredient_name, baseline_qty in recipe_baselines.items():
            ingredient_history = history.get(ingredient_name, [])
            parsed_history = [
                {
                    "ordered_at": datetime.fromisoformat(str(item["ordered_at"]).replace("Z", "+00:00")),
                    "quantity": float(item["quantity"]),
                }
                for item in ingredient_history
            ]

            recent_rows = [item for item in parsed_history if item["ordered_at"].replace(tzinfo=None) >= recent_cutoff]
            recent_total = sum(item["quantity"] for item in recent_rows)
            recent_days = {item["ordered_at"].date() for item in recent_rows}
            recent_daily_avg = recent_total / max(len(recent_days), 1)

            same_month_rows = [item for item in parsed_history if item["ordered_at"].month == now.month]
            same_month_total = sum(item["quantity"] for item in same_month_rows)
            same_month_days = {item["ordered_at"].date() for item in same_month_rows}
            seasonal_daily_avg = same_month_total / max(len(same_month_days), 1)

            usage_multiplier = 1 + max(ingredient_usage.get(ingredient_name, 1) - 1, 0) * 0.08
            season_factor = seasonal_factor_for(ingredient_name, now.month)
            history_projection = max(recent_daily_avg * planning_days, seasonal_daily_avg * planning_days)
            predicted_required = max(baseline_qty * usage_multiplier, history_projection)
            predicted_required = round(predicted_required * season_factor, 2)

            current_stock = round(float(inventory.get(ingredient_name, {}).get("current_stock", 0.0)), 2)
            unit = str(inventory.get(ingredient_name, {}).get("unit", "kg"))
            recommended_order = round(max(predicted_required - current_stock, 0.0), 2)
            if recommended_order <= 0:
                continue

            notes = (
                f"Baseline {baseline_qty:.2f}{unit}, recent30 {recent_total:.2f}{unit}, "
                f"history projection {history_projection:.2f}{unit}, season x{season_factor:.2f}."
            )
            rows.append(
                InventoryPlanRow(
                    ingredient=ingredient_name,
                    unit=unit,
                    available_stock=current_stock,
                    recipe_baseline_quantity=round(baseline_qty, 2),
                    recent_30d_quantity=round(recent_total, 2),
                    predicted_required_quantity=predicted_required,
                    recommended_order_quantity=recommended_order,
                    seasonal_factor=round(season_factor, 2),
                    notes=notes,
                )
            )

        rows.sort(key=lambda row: row.recommended_order_quantity, reverse=True)
        return rows

    async def _generate_summary(
        self,
        dishes: list[MenuDish],
        rows: list[InventoryPlanRow],
        include_summary: bool,
    ) -> str | None:
        if not include_summary:
            return None

        if not rows:
            return "No ingredient replenishment is required for the selected planning window."

        if not self.orchestrator:
            return None

        top_rows = [row.model_dump() for row in rows[:6]]
        prompt = (
            "Summarize this restaurant inventory recommendation for an ops manager. "
            "Keep it concise, practical, and in markdown bullets.\n\n"
            f"Menu dishes: {json.dumps([dish.model_dump() for dish in dishes])}\n"
            f"Recommended orders: {json.dumps(top_rows)}"
        )
        response = await self.orchestrator.handle(
            OrchestrationRequest(
                user_prompt=prompt,
                preferred_output=OutputFormat.MARKDOWN,
            )
        )
        return response.response.content

    def _log_started(
        self,
        *,
        request_id: str,
        user_id: int,
        planning_days: int,
        include_summary: bool,
        menu_text: str | None,
        filename: str | None,
    ) -> None:
        if self.observability:
            self.observability.log_plan_started(
                request_id=request_id,
                user_id=user_id,
                planning_days=planning_days,
                include_summary=include_summary,
                menu_text=menu_text,
                filename=filename,
            )

    def _log_completed(self, *, request_id: str, response: RestaurantPlanResponse) -> None:
        if self.observability:
            self.observability.log_plan_completed(request_id=request_id, response=response)

    def _log_failed(
        self,
        *,
        request_id: str,
        user_id: int,
        planning_days: int,
        stage: str,
        exc: Exception,
        menu_text: str | None,
        filename: str | None,
    ) -> None:
        if self.observability:
            self.observability.log_plan_failed(
                request_id=request_id,
                user_id=user_id,
                planning_days=planning_days,
                stage=stage,
                exc=exc,
                menu_text=menu_text,
                filename=filename,
            )
