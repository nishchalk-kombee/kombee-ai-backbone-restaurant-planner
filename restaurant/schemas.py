from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class RestaurantUser(BaseModel):
    user_id: int
    name: str
    city: str


class DatabaseStatus(BaseModel):
    connected: bool
    schema_ready: bool
    database_name: str
    users: int = 0
    products: int = 0
    orders: int = 0
    order_details: int = 0
    recent_orders_30d: int = 0
    last_order_at: datetime | None = None
    message: str | None = None


class MenuDish(BaseModel):
    dish_name: str
    servings: int = Field(default=12, ge=1)


class RestaurantPlanRequest(BaseModel):
    user_id: int = Field(default=1, ge=1)
    planning_days: int = Field(default=7, ge=1, le=30)
    menu_text: str
    include_summary: bool = True


class InventoryPlanRow(BaseModel):
    ingredient: str
    unit: str
    available_stock: float
    recipe_baseline_quantity: float
    recent_30d_quantity: float
    predicted_required_quantity: float
    recommended_order_quantity: float
    seasonal_factor: float
    notes: str


class RestaurantPlanResponse(BaseModel):
    user_id: int
    planning_days: int
    raw_menu_text: str
    extracted_menu: list[MenuDish]
    rows: list[InventoryPlanRow]
    retrieval_snippets: list[str]
    backbone_summary: str | None = None
    totals: dict[str, Any]
    generated_at: datetime
