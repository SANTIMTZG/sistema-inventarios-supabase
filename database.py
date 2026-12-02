from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator


@contextmanager
def transaction() -> Iterator[Any]:
    """Open a PostgreSQL transaction and always close its connection."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL no está configurada.")

    import psycopg

    connection = psycopg.connect(database_url)
    try:
        with connection.transaction():
            yield connection
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def authenticate_user(email: str, password: str) -> dict[str, str] | None:
    """Authenticate using a parameterized query when PostgreSQL is configured."""
    if not os.getenv("DATABASE_URL"):
        return None

    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT u.id, u.full_name, r.name
                FROM app_user AS u
                JOIN role AS r ON r.id = u.role_id
                WHERE u.email = %s
                  AND u.active = TRUE
                  AND u.password_hash = crypt(%s, u.password_hash)
                LIMIT 1
                """,
                (email, password),
            )
            row = cursor.fetchone()

    return {"id": str(row[0]), "name": row[1], "role": row[2]} if row else None
