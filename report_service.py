"""Parameterized PostgreSQL reports and dashboard chart datasets."""

from __future__ import annotations

from datetime import date
from typing import Any

from database import transaction


def inventory_valuation_report(
    warehouse_id: int | None = None,
) -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT warehouse, category, SUM(quantity) AS units,
                       SUM(inventory_value) AS inventory_value
                FROM v_inventory_status
                WHERE warehouse_id = COALESCE(%s, warehouse_id)
                GROUP BY warehouse, category
                ORDER BY warehouse, inventory_value DESC
                """,
                (warehouse_id,),
            )
            return cursor.fetchall()


def kardex_report(
    sku: str,
    start_at: date,
    end_at: date,
) -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT folio, created_at, kind, source_warehouse,
                       target_warehouse, sku, product_name, quantity,
                       unit_cost, line_total
                FROM v_movement_detail
                WHERE (%s = '' OR sku = %s)
                  AND created_at >= %s
                  AND created_at < %s::date + INTERVAL '1 day'
                ORDER BY created_at, folio
                """,
                (sku.strip().upper(), sku.strip().upper(), start_at, end_at),
            )
            return cursor.fetchall()


def rotation_report(days: int = 30) -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT i.sku, i.product_name, i.warehouse, i.quantity,
                       fn_product_rotation(i.product_id, %s) AS rotation,
                       i.stock_status
                FROM v_inventory_status i
                ORDER BY rotation DESC, i.product_name
                """,
                (max(1, min(int(days), 365)),),
            )
            return cursor.fetchall()


def warehouse_chart() -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT warehouse, SUM(quantity), SUM(inventory_value)
                FROM v_inventory_status
                GROUP BY warehouse ORDER BY warehouse
                """
            )
            return cursor.fetchall()


def category_chart() -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT category, SUM(inventory_value)
                FROM v_inventory_status
                GROUP BY category ORDER BY SUM(inventory_value) DESC
                """
            )
            return cursor.fetchall()


def movement_trend_chart(days: int = 30) -> list[tuple[Any, ...]]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT DATE(created_at), kind, SUM(quantity)
                FROM v_movement_detail
                WHERE created_at >= CURRENT_DATE - make_interval(days => %s)
                GROUP BY DATE(created_at), kind
                ORDER BY DATE(created_at), kind
                """,
                (max(1, min(int(days), 365)),),
            )
            return cursor.fetchall()
