from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from random import Random
from typing import Any, Iterator
from urllib.parse import urlparse

from restaurant.constants import ingredient_catalog, vegetarian_filler_catalog


@dataclass(slots=True)
class DataGenerationSummary:
    database_name: str
    users: int
    products: int
    orders: int
    order_details: int
    lookback_days: int
    generated_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class RestaurantPostgresBuilder:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def create_schema(self, drop_existing: bool = False) -> str:
        with self._session() as connection:
            if drop_existing:
                connection.execute(
                    """
                    DROP TABLE IF EXISTS order_details;
                    DROP TABLE IF EXISTS orders;
                    DROP TABLE IF EXISTS products;
                    DROP TABLE IF EXISTS users;
                    """
                )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    city TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY,
                    sku TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    unit TEXT NOT NULL,
                    current_stock DOUBLE PRECISION NOT NULL,
                    reorder_level DOUBLE PRECISION NOT NULL DEFAULT 0,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    order_id BIGINT PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(user_id),
                    ordered_at TIMESTAMPTZ NOT NULL,
                    total_amount DOUBLE PRECISION NOT NULL DEFAULT 0
                );
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS order_details (
                    order_detail_id BIGSERIAL PRIMARY KEY,
                    order_id BIGINT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
                    product_id INTEGER NOT NULL REFERENCES products(product_id),
                    quantity DOUBLE PRECISION NOT NULL,
                    unit_price DOUBLE PRECISION NOT NULL DEFAULT 0
                );
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_orders_user_date ON orders(user_id, ordered_at DESC);"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_order_details_order ON order_details(order_id);"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);"
            )
            row = connection.execute("SELECT current_database() AS database_name").fetchone()
            return str(row[0]) if row else self._database_label()

    def populate_data(
        self,
        users: int,
        products: int,
        orders_per_user: int,
        lookback_days: int,
        reset: bool = False,
    ) -> DataGenerationSummary:
        self.create_schema(drop_existing=False)

        rng = Random(42)
        cities = [
            "Surat",
            "Ahmedabad",
            "Mumbai",
            "Pune",
            "Bengaluru",
            "Delhi",
            "Jaipur",
            "Hyderabad",
            "Indore",
            "Vadodara",
        ]
        ingredient_products = []
        for index, ingredient in enumerate(ingredient_catalog(), start=1):
            ingredient_products.append(
                {
                    "product_id": index,
                    "sku": f"ING-{index:05d}",
                    "name": ingredient["name"],
                    "category": "ingredient-veg",
                    "unit": ingredient["unit"],
                    "current_stock": round(rng.uniform(10, 140), 2),
                    "reorder_level": round(rng.uniform(4, 18), 2),
                }
            )

        filler_count = max(products - len(ingredient_products), 0)
        start_id = len(ingredient_products) + 1
        filler_products = [
            {
                "product_id": int(product["product_id"]),
                "sku": f"SKU-{int(product['product_id']):06d}",
                "name": str(product["name"]),
                "category": str(product["category"]),
                "unit": str(product["unit"]),
                "current_stock": round(rng.uniform(20, 250), 2),
                "reorder_level": round(rng.uniform(5, 30), 2),
            }
            for product in vegetarian_filler_catalog(filler_count, start_id=start_id)
        ]

        all_products = ingredient_products + filler_products
        ingredient_weights = self._ingredient_weights(ingredient_products)
        filler_product_ids = [product["product_id"] for product in filler_products]
        product_units = {product["product_id"]: product["unit"] for product in all_products}
        product_prices = {
            product["product_id"]: round(rng.uniform(20, 240), 2)
            for product in all_products
        }

        user_rows = [
            (user_id, f"Restaurant Ops {user_id:02d}", cities[(user_id - 1) % len(cities)])
            for user_id in range(1, users + 1)
        ]

        with self._session() as connection:
            if reset:
                connection.execute("TRUNCATE TABLE order_details, orders, products, users RESTART IDENTITY CASCADE")

            with connection.cursor() as cursor:
                cursor.executemany(
                    """
                    INSERT INTO users (user_id, name, city)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (user_id)
                    DO UPDATE SET name = EXCLUDED.name, city = EXCLUDED.city
                    """,
                    user_rows,
                )
                cursor.executemany(
                    """
                    INSERT INTO products (product_id, sku, name, category, unit, current_stock, reorder_level)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (product_id)
                    DO UPDATE SET
                        sku = EXCLUDED.sku,
                        name = EXCLUDED.name,
                        category = EXCLUDED.category,
                        unit = EXCLUDED.unit,
                        current_stock = EXCLUDED.current_stock,
                        reorder_level = EXCLUDED.reorder_level
                    """,
                    [
                        (
                            product["product_id"],
                            product["sku"],
                            product["name"],
                            product["category"],
                            product["unit"],
                            product["current_stock"],
                            product["reorder_level"],
                        )
                        for product in all_products
                    ],
                )

            next_order_row = connection.execute(
                "SELECT COALESCE(MAX(order_id), 0) + 1 AS next_order_id FROM orders"
            ).fetchone()
            next_order_id = int(next_order_row[0] if next_order_row else 1)
            order_batch: list[tuple[int, int, datetime, float]] = []
            detail_batch: list[tuple[int, int, float, float]] = []
            now = datetime.now(timezone.utc)

            for user_id in range(1, users + 1):
                for _ in range(orders_per_user):
                    ordered_at = now - timedelta(
                        days=rng.randint(0, max(lookback_days - 1, 1)),
                        hours=rng.randint(0, 23),
                        minutes=rng.randint(0, 59),
                    )
                    line_target = rng.randint(5, 15)
                    relevant_lines = min(line_target, rng.randint(3, min(8, line_target)))
                    filler_lines = max(line_target - relevant_lines, 0)
                    aggregated_lines: dict[int, float] = {}

                    chosen_relevant = rng.choices(ingredient_products, weights=ingredient_weights, k=relevant_lines)
                    for product in chosen_relevant:
                        product_id = int(product["product_id"])
                        aggregated_lines[product_id] = aggregated_lines.get(product_id, 0.0) + self._quantity_for_unit(
                            str(product["unit"]), rng, ingredient=True
                        )

                    if filler_product_ids and filler_lines:
                        sampled_fillers = rng.sample(filler_product_ids, k=min(filler_lines, len(filler_product_ids)))
                        for product_id in sampled_fillers:
                            aggregated_lines[product_id] = aggregated_lines.get(product_id, 0.0) + self._quantity_for_unit(
                                product_units[product_id], rng, ingredient=False
                            )

                    total_amount = 0.0
                    for product_id, quantity in aggregated_lines.items():
                        price = product_prices[product_id]
                        total_amount += quantity * price
                        detail_batch.append((next_order_id, product_id, round(quantity, 2), price))

                    order_batch.append((next_order_id, user_id, ordered_at, round(total_amount, 2)))
                    next_order_id += 1

                    if len(order_batch) >= 1000:
                        self._flush_batches(connection, order_batch, detail_batch)
                        order_batch.clear()
                        detail_batch.clear()

            if order_batch:
                self._flush_batches(connection, order_batch, detail_batch)

            counts = {
                table_name: int(connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0])
                for table_name in ["users", "products", "orders", "order_details"]
            }
            database_row = connection.execute("SELECT current_database() AS database_name").fetchone()
            return DataGenerationSummary(
                database_name=str(database_row[0]) if database_row else self._database_label(),
                users=counts["users"],
                products=counts["products"],
                orders=counts["orders"],
                order_details=counts["order_details"],
                lookback_days=lookback_days,
                generated_at=datetime.now(timezone.utc).isoformat(),
            )

    def _flush_batches(
        self,
        connection: Any,
        orders: list[tuple[int, int, datetime, float]],
        details: list[tuple[int, int, float, float]],
    ) -> None:
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO orders (order_id, user_id, ordered_at, total_amount) VALUES (%s, %s, %s, %s)",
                orders,
            )
            cursor.executemany(
                "INSERT INTO order_details (order_id, product_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                details,
            )

    def _ingredient_weights(self, ingredient_products: list[dict[str, Any]]) -> list[float]:
        heavy_hitters = {
            "Tomato": 1.5,
            "Onion": 1.55,
            "Oil": 1.35,
            "Rice": 1.3,
            "Flour": 1.28,
            "Paneer": 1.18,
            "Butter": 1.12,
        }
        return [heavy_hitters.get(str(product["name"]), 1.0) for product in ingredient_products]

    def _quantity_for_unit(self, unit: str, rng: Random, ingredient: bool) -> float:
        if unit == "kg":
            return rng.uniform(2.5, 18.0) if ingredient else rng.uniform(1.0, 14.0)
        if unit == "ltr":
            return rng.uniform(1.0, 8.0) if ingredient else rng.uniform(0.5, 6.0)
        return rng.randint(6, 48) if ingredient else rng.randint(3, 24)

    def _database_label(self) -> str:
        parsed = urlparse(self.database_url)
        database_name = parsed.path.lstrip("/") or "postgres"
        host = parsed.hostname or "localhost"
        port = parsed.port or 5432
        return f"{host}:{port}/{database_name}"

    @contextmanager
    def _session(self) -> Iterator[Any]:
        try:
            import psycopg
        except ImportError as exc:
            raise RuntimeError("psycopg is not installed. Run `pip install -r requirements.txt`.") from exc

        connection = psycopg.connect(self.database_url)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

