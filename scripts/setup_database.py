"""Apply the PostgreSQL schema and deterministic academic seed."""

from __future__ import annotations

import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def execute_file(connection, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    connection.execute(sql, prepare=False)


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL no está configurada.")

    import psycopg

    with psycopg.connect(database_url, autocommit=True) as connection:
        execute_file(connection, ROOT / "database" / "schema.sql")
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM product")
            product_count = cursor.fetchone()[0]
        if product_count == 0:
            execute_file(connection, ROOT / "database" / "seed.sql")

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM information_schema.tables
                     WHERE table_schema = 'public' AND table_type = 'BASE TABLE'),
                    (SELECT COUNT(*) FROM product),
                    (SELECT COUNT(*) FROM inventory_balance),
                    (SELECT COUNT(*) FROM inventory_movement),
                    (SELECT COUNT(*) FROM material_request),
                    (SELECT COUNT(*) FROM incident),
                    (SELECT COUNT(*) FROM audit_log)
                """
            )
            counts = cursor.fetchone()

    print(
        "Base instalada: "
        f"{counts[0]} tablas, "
        f"{sum(counts[1:])} registros principales."
    )


if __name__ == "__main__":
    main()
