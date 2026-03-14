from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from restaurant.schemas import RestaurantPlanResponse


class RestaurantExecutionLogger:
    def __init__(self, log_dir: Path | str = Path("logs"), log_level: str = "INFO") -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.log_dir / "restaurant-execution.log"
        logger_name = f"kombee_restaurant.{abs(hash(str(self.log_path.resolve())))}"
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

    def close(self) -> None:
        for handler in list(self.logger.handlers):
            handler.flush()
            handler.close()
            self.logger.removeHandler(handler)

    def log_plan_started(
        self,
        *,
        request_id: str,
        user_id: int,
        planning_days: int,
        include_summary: bool,
        menu_text: str | None,
        filename: str | None,
    ) -> None:
        self._emit(
            "restaurant_plan_started",
            {
                "status": "in_progress",
                "request_id": request_id,
                "user_id": user_id,
                "planning_days": planning_days,
                "include_summary": include_summary,
                "menu_file": filename,
                "menu_text_chars": len(menu_text or ""),
                "menu_preview": self._preview(menu_text or ""),
            },
        )

    def log_plan_completed(
        self,
        *,
        request_id: str,
        response: RestaurantPlanResponse,
    ) -> None:
        self._emit(
            "restaurant_plan_completed",
            {
                "status": "success",
                "request_id": request_id,
                "user_id": response.user_id,
                "planning_days": response.planning_days,
                "dishes_detected": len(response.extracted_menu),
                "ingredients_to_order": len(response.rows),
                "total_recommended_quantity": response.totals.get("total_recommended_quantity", 0),
                "summary_generated": bool(response.backbone_summary),
                "top_ingredients": [row.ingredient for row in response.rows[:5]],
                "response_preview": self._preview(response.backbone_summary or response.raw_menu_text),
            },
        )

    def log_plan_failed(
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
        self._emit(
            "restaurant_plan_failed",
            {
                "status": "error",
                "request_id": request_id,
                "user_id": user_id,
                "planning_days": planning_days,
                "stage": stage,
                "menu_file": filename,
                "menu_text_chars": len(menu_text or ""),
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "menu_preview": self._preview(menu_text or ""),
            },
            level="error",
        )

    def _emit(self, event: str, payload: dict[str, Any], level: str = "info") -> None:
        record = {
            "event": event,
            "source": "restaurant",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **payload,
        }
        message = json.dumps(record, default=str)
        log_method = getattr(self.logger, level, self.logger.info)
        log_method(message)

    def _preview(self, text: str, limit: int = 500) -> str:
        if len(text) <= limit:
            return text
        return f"{text[:limit]}...[truncated {len(text) - limit} chars]"
