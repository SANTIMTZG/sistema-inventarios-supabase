from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator


class DatabaseUnavailable(RuntimeError):
    """Raised when PostgreSQL cannot be reached or is not configured."""


ISOLATION_LEVELS = {
    "READ COMMITTED",
    "REPEATABLE READ",
    "SERIALIZABLE",
}


def database_configured() -> bool:
    return bool(os.getenv("DATABASE_URL"))


@contextmanager
def transaction(isolation_level: str = "READ COMMITTED") -> Iterator[Any]:
    """Open a PostgreSQL transaction and always close its connection."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise DatabaseUnavailable("DATABASE_URL no está configurada.")
    normalized_isolation = isolation_level.strip().upper()
    if normalized_isolation not in ISOLATION_LEVELS:
        raise ValueError("Nivel de aislamiento no permitido.")

    try:
        import psycopg
    except ImportError as error:
        raise DatabaseUnavailable(
            "psycopg no está instalado. Ejecuta pip install -r requirements.txt."
        ) from error

    try:
        connection = psycopg.connect(database_url, connect_timeout=10)
    except Exception as error:
        raise DatabaseUnavailable(
            "No fue posible conectar con PostgreSQL de Supabase."
        ) from error
    try:
        with connection.transaction():
            connection.execute(
                f"SET TRANSACTION ISOLATION LEVEL {normalized_isolation}"
            )
            yield connection
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def health_check() -> dict[str, Any]:
    """Return a small, non-sensitive database readiness summary."""
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT current_database(), current_user,
                       (SELECT COUNT(*) FROM information_schema.tables
                        WHERE table_schema = 'public' AND table_type = 'BASE TABLE')
                """
            )
            database_name, database_user, table_count = cursor.fetchone()
    return {
        "database": database_name,
        "user": database_user,
        "tables": table_count,
        "status": "connected",
    }


def authenticate_user(email: str, password: str) -> dict[str, str] | None:
    """Authenticate using a parameterized query when PostgreSQL is configured."""
    try:
        import bcrypt
    except ImportError as error:
        raise DatabaseUnavailable(
            "bcrypt no está instalado. Ejecuta pip install -r requirements.txt."
        ) from error

    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT u.id, u.full_name, r.name, u.password_hash
                FROM app_user AS u
                JOIN role AS r ON r.id = u.role_id
                WHERE u.email = %s
                  AND u.active = TRUE
                LIMIT 1
                """,
                (email,),
            )
            row = cursor.fetchone()
            password_matches = bool(
                row
                and bcrypt.checkpw(
                    password.encode("utf-8"),
                    row[3].encode("utf-8"),
                )
            )
            if password_matches:
                cursor.execute(
                    "UPDATE app_user SET last_login_at = NOW() WHERE id = %s",
                    (row[0],),
                )

    return (
        {"id": str(row[0]), "name": row[1], "role": row[2]}
        if password_matches
        else None
    )
