from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backbone.config import get_settings
from restaurant.bootstrap import RestaurantPostgresBuilder


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate PostgreSQL data for Restaurant Planner inventory planning.")
    parser.add_argument("--database-url", default=get_settings().restaurant_database_url)
    parser.add_argument("--users", type=int, default=10)
    parser.add_argument("--products", type=int, default=50000)
    parser.add_argument("--orders-per-user", type=int, default=2000)
    parser.add_argument("--lookback-days", type=int, default=180)
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    builder = RestaurantPostgresBuilder(args.database_url)
    summary = builder.populate_data(
        users=args.users,
        products=args.products,
        orders_per_user=args.orders_per_user,
        lookback_days=args.lookback_days,
        reset=args.reset,
    )
    print(json.dumps(summary.to_dict(), indent=2))


if __name__ == "__main__":
    main()
