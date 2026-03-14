from functools import lru_cache

from fastapi import Depends

from backbone.config import Settings, get_settings
from backbone.dependencies import get_orchestrator
from backbone.orchestrator import AIOrchestrator
from restaurant.database import RestaurantDatabase
from restaurant.ingestion import MenuIngestionService
from restaurant.observability import RestaurantExecutionLogger
from restaurant.service import RestaurantInventoryPlanner
from restaurant.vectorstore import MenuKnowledgeBase


@lru_cache(maxsize=1)
def get_restaurant_logger() -> RestaurantExecutionLogger:
    settings = get_settings()
    return RestaurantExecutionLogger(log_level=settings.log_level)


def get_restaurant_planner(
    settings: Settings = Depends(get_settings),
    orchestrator: AIOrchestrator = Depends(get_orchestrator),
    logger: RestaurantExecutionLogger = Depends(get_restaurant_logger),
) -> RestaurantInventoryPlanner:
    return RestaurantInventoryPlanner(
        db=RestaurantDatabase(settings.restaurant_database_url),
        knowledge_base=MenuKnowledgeBase(settings.restaurant_menu_store_path),
        ingestion=MenuIngestionService(),
        orchestrator=orchestrator,
        observability=logger,
    )
