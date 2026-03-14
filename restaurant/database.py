from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator
from urllib.parse import urlparse

from restaurant.schemas import DatabaseStatus, RestaurantUser


class RestaurantDatabase:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def get_status(self) -> DatabaseStatus:
        try:
            with self._session() as connection:
                database_name = self._database_name(connection)
                if not self._schema_exists(connection):
                    return DatabaseStatus(
                        connected=True,
                        schema_ready=False,
                        database_name=database_name,
                        message=(
                            "Restaurant planner tables are missing. Run scripts/create_restaurant_schema.py "
                            "and scripts/generate_restaurant_data.py first."
                        ),
                    )

                counts = self._count_rows(connection)
                recent_orders_row = connection.execute(
                    "SELECT COUNT(*) AS count FROM orders WHERE ordered_at >= NOW() - INTERVAL '30 days'"
                ).fetchone()
                last_order_row = connection.execute(
                    "SELECT MAX(ordered_at) AS last_order_at FROM orders"
                ).fetchone()
                return DatabaseStatus(
                    connected=True,
                    schema_ready=True,
                    database_name=database_name,
                    users=int(counts["users"]),
                    products=int(counts["products"]),
                    orders=int(counts["orders"]),
                    order_details=int(counts["order_details"]),
                    recent_orders_30d=int(recent_orders_row["count"] if recent_orders_row else 0),
                    last_order_at=last_order_row["last_order_at"] if last_order_row else None,
                )
        except Exception as exc:
            return DatabaseStatus(
                connected=False,
                schema_ready=False,
                database_name=self._database_label(),
                message=str(exc),
            )

    def list_users(self) -> list[RestaurantUser]:
        status = self.get_status()
        if not status.connected or not status.schema_ready:
            return []

        with self._session() as connection:
            rows = connection.execute(
                "SELECT user_id, name, city FROM users ORDER BY user_id"
            ).fetchall()
        return [RestaurantUser(**dict(row)) for row in rows]

    def fetch_inventory_and_history(
        self,
        user_id: int,
        ingredient_names: list[str],
        lookback_days: int = 180,
    ) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
        normalized_names = sorted({name for name in ingredient_names if name})
        if not normalized_names:
            return {}, {}

        with self._session() as connection:
            inventory_rows = connection.execute(
                """
                SELECT name, current_stock, unit
                FROM products
                WHERE name = ANY(%s)
                ORDER BY name
                """,
                (normalized_names,),
            ).fetchall()
            history_rows = connection.execute(
                """
                SELECT p.name, o.ordered_at, od.quantity
                FROM order_details od
                JOIN orders o ON o.order_id = od.order_id
                JOIN products p ON p.product_id = od.product_id
                WHERE o.user_id = %s
                  AND p.name = ANY(%s)
                  AND o.ordered_at >= NOW() - (%s * INTERVAL '1 day')
                ORDER BY o.ordered_at DESC
                """,
                (user_id, normalized_names, lookback_days),
            ).fetchall()

        inventory = {
            row["name"]: {
                "current_stock": float(row["current_stock"]),
                "unit": row["unit"],
            }
            for row in inventory_rows
        }
        history: dict[str, list[dict[str, Any]]] = {}
        for row in history_rows:
            ingredient_history = history.setdefault(row["name"], [])
            ordered_at = row["ordered_at"]
            ingredient_history.append(
                {
                    "ordered_at": ordered_at.isoformat() if hasattr(ordered_at, "isoformat") else str(ordered_at),
                    "quantity": float(row["quantity"]),
                }
            )
        return inventory, history

    def _schema_exists(self, connection: Any) -> bool:
        row = connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name = ANY(%s)
            """,
            (["users", "products", "orders", "order_details"],),
        ).fetchone()
        return bool(row and int(row["count"]) == 4)

    def _count_rows(self, connection: Any) -> dict[str, int]:
        tables = ["users", "products", "orders", "order_details"]
        return {
            table_name: int(connection.execute(f"SELECT COUNT(*) AS count FROM {table_name}").fetchone()["count"])
            for table_name in tables
        }

    def _database_name(self, connection: Any) -> str:
        row = connection.execute("SELECT current_database() AS database_name").fetchone()
        return str(row["database_name"]) if row else self._database_label()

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
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError("psycopg is not installed. Run `pip install -r requirements.txt`.") from exc

        connection = psycopg.connect(self.database_url, row_factory=dict_row)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

