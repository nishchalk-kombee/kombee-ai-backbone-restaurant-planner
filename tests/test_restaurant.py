import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from restaurant.constants import NON_VEGETARIAN_TERMS, RECIPES, vegetarian_filler_catalog
from restaurant.ingestion import MenuIngestionService
from restaurant.observability import RestaurantExecutionLogger
from restaurant.schemas import DatabaseStatus, RestaurantUser
from restaurant.service import RestaurantInventoryPlanner
from restaurant.vectorstore import MenuKnowledgeBase


class FakeReadyRepository:
    def get_status(self) -> DatabaseStatus:
        return DatabaseStatus(
            connected=True,
            schema_ready=True,
            database_name="test-db",
            users=2,
            products=32,
            orders=40,
            order_details=120,
            recent_orders_30d=12,
        )

    def list_users(self) -> list[RestaurantUser]:
        return [
            RestaurantUser(user_id=1, name="Restaurant Ops 01", city="Surat"),
            RestaurantUser(user_id=2, name="Restaurant Ops 02", city="Pune"),
        ]

    def fetch_inventory_and_history(self, user_id, ingredient_names, lookback_days=180):
        del user_id, lookback_days
        now = datetime.now(timezone.utc)
        inventory = {
            name: {"current_stock": 2.5, "unit": "ltr" if name in {"Oil", "Curd", "Cream"} else "kg"}
            for name in ingredient_names
        }
        history = {
            name: [
                {"ordered_at": (now - timedelta(days=5)).isoformat(), "quantity": 10.0},
                {"ordered_at": (now - timedelta(days=18)).isoformat(), "quantity": 8.0},
            ]
            for name in ingredient_names
        }
        return inventory, history


class FakeUnavailableRepository:
    def __init__(self, connected: bool, schema_ready: bool, orders: int, message: str):
        self.status = DatabaseStatus(
            connected=connected,
            schema_ready=schema_ready,
            database_name="test-db",
            users=0,
            products=0,
            orders=orders,
            order_details=0,
            recent_orders_30d=0,
            message=message,
        )

    def get_status(self) -> DatabaseStatus:
        return self.status

    def list_users(self) -> list[RestaurantUser]:
        return []

    def fetch_inventory_and_history(self, user_id, ingredient_names, lookback_days=180):
        del user_id, ingredient_names, lookback_days
        return {}, {}


class RestaurantTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        base_path = Path(self.temp_dir.name)
        self.planner = RestaurantInventoryPlanner(
            db=FakeReadyRepository(),
            knowledge_base=MenuKnowledgeBase(base_path / "menu_store"),
            ingestion=MenuIngestionService(),
            orchestrator=None,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_menu_ingestion_extracts_dishes_and_servings(self):
        ingestion = MenuIngestionService()
        dishes = ingestion.parse_dishes(
            "Paneer Butter Masala x 18\nButter Naan - 36\nDal Tadka: 20"
        )

        parsed = {dish.dish_name: dish.servings for dish in dishes}
        self.assertEqual(parsed["Paneer Butter Masala"], 18)
        self.assertEqual(parsed["Butter Naan"], 36)
        self.assertEqual(parsed["Dal Tadka"], 20)

    def test_list_users_comes_from_repository(self):
        users = self.planner.list_users()
        self.assertEqual(len(users), 2)
        self.assertEqual(users[0].city, "Surat")

    def test_catalog_and_generated_fillers_are_vegetarian_only(self):
        combined_text = " ".join(RECIPES.keys())
        combined_text += " " + " ".join(
            str(item["ingredient"])
            for recipe in RECIPES.values()
            for item in recipe
        )
        combined_text += " " + " ".join(str(item["name"]) for item in vegetarian_filler_catalog(60, start_id=1000))
        lowered = combined_text.lower()
        for term in NON_VEGETARIAN_TERMS:
            self.assertNotIn(term, lowered)

    async def test_plan_returns_order_rows_for_large_menu(self):
        result = await self.planner.plan(
            user_id=1,
            planning_days=7,
            include_summary=False,
            menu_text="Paneer Butter Masala x 120\nButter Naan x 160\nVeg Biryani x 80",
        )

        self.assertGreater(len(result.extracted_menu), 0)
        self.assertGreater(len(result.rows), 0)
        ordered_ingredients = {row.ingredient for row in result.rows}
        self.assertTrue({"Paneer", "Flour", "Rice"}.intersection(ordered_ingredients))

    async def test_plan_writes_restaurant_execution_logs(self):
        log_dir = Path(self.temp_dir.name) / "logs"
        logger = RestaurantExecutionLogger(log_dir)
        planner = RestaurantInventoryPlanner(
            db=FakeReadyRepository(),
            knowledge_base=MenuKnowledgeBase(Path(self.temp_dir.name) / "logging_store"),
            ingestion=MenuIngestionService(),
            orchestrator=None,
            observability=logger,
        )

        try:
            result = await planner.plan(
                user_id=1,
                planning_days=7,
                include_summary=False,
                menu_text="Paneer Butter Masala x 24\nButter Naan x 30",
            )

            self.assertGreater(len(result.rows), 0)
            log_path = log_dir / "restaurant-execution.log"
            self.assertTrue(log_path.exists())
            log_text = log_path.read_text(encoding="utf-8")
            self.assertIn("restaurant_plan_started", log_text)
            self.assertIn("restaurant_plan_completed", log_text)
        finally:
            logger.close()

    async def test_plan_requires_database_connection(self):
        planner = RestaurantInventoryPlanner(
            db=FakeUnavailableRepository(False, False, 0, "PostgreSQL is offline."),
            knowledge_base=MenuKnowledgeBase(Path(self.temp_dir.name) / "offline_store"),
            ingestion=MenuIngestionService(),
            orchestrator=None,
        )

        with self.assertRaises(ValueError):
            await planner.plan(
                user_id=1,
                planning_days=7,
                include_summary=False,
                menu_text="Paneer Butter Masala x 20",
            )

    async def test_plan_requires_ready_schema_and_data(self):
        planner = RestaurantInventoryPlanner(
            db=FakeUnavailableRepository(True, False, 0, "Schema missing."),
            knowledge_base=MenuKnowledgeBase(Path(self.temp_dir.name) / "schema_store"),
            ingestion=MenuIngestionService(),
            orchestrator=None,
        )

        with self.assertRaises(ValueError):
            await planner.plan(
                user_id=1,
                planning_days=7,
                include_summary=False,
                menu_text="Paneer Butter Masala x 20",
            )


if __name__ == "__main__":
    unittest.main()
