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
    parser = argparse.ArgumentParser(description="Create PostgreSQL schema for Restaurant Planner tables.")
    parser.add_argument("--database-url", default=get_settings().restaurant_database_url)
    parser.add_argument("--drop-existing", action="store_true")
    args = parser.parse_args()

    builder = RestaurantPostgresBuilder(args.database_url)
    database_name = builder.create_schema(drop_existing=args.drop_existing)
    print(json.dumps({"database_name": database_name, "schema_ready": True}, indent=2))


if __name__ == "__main__":
    main()
