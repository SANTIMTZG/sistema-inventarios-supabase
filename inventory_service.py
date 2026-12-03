from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable

from database import transaction


class ValidationError(ValueError):
    pass


class AuthorizationError(PermissionError):
    pass


@dataclass(frozen=True)
class MovementItem:
    product_id: int
    quantity: Decimal
    unit_cost: Decimal


def _decimal(value: Any, field: str, *, allow_zero: bool = True) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError) as error:
        raise ValidationError(f"{field} debe ser un número válido.") from error
    if result < 0 or (not allow_zero and result == 0):
        qualifier = "mayor que cero" if not allow_zero else "igual o mayor que cero"
        raise ValidationError(f"{field} debe ser {qualifier}.")
    return result


def normalize_product_payload(
    sku: str,
    name: str,
    category_id: int,
    unit: str,
    unit_cost: Any,
    minimum_stock: Any,
) -> dict[str, Any]:
    normalized_sku = (sku or "").strip().upper()
    normalized_name = (name or "").strip()
    normalized_unit = (unit or "").strip()
    if not normalized_sku or len(normalized_sku) > 40:
        raise ValidationError("El SKU es obligatorio y admite hasta 40 caracteres.")
    if not normalized_name or len(normalized_name) > 160:
        raise ValidationError("El nombre es obligatorio y admite hasta 160 caracteres.")
    if not normalized_unit or len(normalized_unit) > 30:
        raise ValidationError("La unidad de medida es obligatoria.")
    if int(category_id) <= 0:
        raise ValidationError("Selecciona una categoría válida.")
    return {
        "sku": normalized_sku,
        "name": normalized_name,
        "category_id": int(category_id),
        "unit": normalized_unit,
        "unit_cost": _decimal(unit_cost, "El costo"),
        "minimum_stock": _decimal(minimum_stock, "El stock mínimo"),
    }


def normalize_movement_items(items: Iterable[dict[str, Any]]) -> list[MovementItem]:
    normalized: list[MovementItem] = []
    seen: set[int] = set()
    for item in items:
        product_id = int(item.get("product_id", 0))
        if product_id <= 0 or product_id in seen:
            raise ValidationError("Cada producto debe ser válido y aparecer una sola vez.")
        seen.add(product_id)
        normalized.append(
            MovementItem(
                product_id=product_id,
                quantity=_decimal(item.get("quantity"), "La cantidad", allow_zero=False),
                unit_cost=_decimal(item.get("unit_cost", 0), "El costo unitario"),
            )
        )
    if not normalized:
        raise ValidationError("Agrega al menos un producto al movimiento.")
    return normalized


def _require_role(cursor: Any, user_id: int, allowed_roles: tuple[str, ...]) -> str:
    cursor.execute(
        """
        SELECT r.name
        FROM app_user AS u
        JOIN role AS r ON r.id = u.role_id
        WHERE u.id = %s AND u.active = TRUE
        """,
        (user_id,),
    )
    row = cursor.fetchone()
    if not row or row[0] not in allowed_roles:
        raise AuthorizationError("El usuario no tiene permiso para realizar esta operación.")
    return row[0]


def list_products(
    search: str = "",
    warehouse_id: int | None = None,
    low_stock_only: bool = False,
) -> list[tuple[Any, ...]]:
    conditions = ["p.active = TRUE"]
    parameters: list[Any] = []
    if search.strip():
        conditions.append("(p.sku ILIKE %s OR p.name ILIKE %s OR c.name ILIKE %s)")
        term = f"%{search.strip()}%"
        parameters.extend([term, term, term])
    if warehouse_id:
        conditions.append("w.id = %s")
        parameters.append(warehouse_id)
    if low_stock_only:
        conditions.append("COALESCE(b.quantity, 0) <= p.minimum_stock")

    query = f"""
        SELECT p.id, p.sku, p.name, c.name, w.name,
               COALESCE(b.quantity, 0), p.unit, p.unit_cost,
               CASE
                 WHEN COALESCE(b.quantity, 0) = 0 THEN 'Agotado'
                 WHEN COALESCE(b.quantity, 0) <= p.minimum_stock THEN 'Bajo'
                 ELSE 'Disponible'
               END
        FROM product AS p
        JOIN category AS c ON c.id = p.category_id
        CROSS JOIN warehouse AS w
        LEFT JOIN inventory_balance AS b
          ON b.product_id = p.id AND b.warehouse_id = w.id
        WHERE {" AND ".join(conditions)}
        ORDER BY p.name, w.name
        LIMIT 500
    """
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            return cursor.fetchall()


def create_product(
    actor_id: int,
    sku: str,
    name: str,
    category_id: int,
    unit: str,
    unit_cost: Any,
    minimum_stock: Any,
) -> int:
    payload = normalize_product_payload(
        sku, name, category_id, unit, unit_cost, minimum_stock
    )
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute(
                """
                INSERT INTO product
                    (category_id, sku, name, unit, unit_cost, minimum_stock)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    payload["category_id"],
                    payload["sku"],
                    payload["name"],
                    payload["unit"],
                    payload["unit_cost"],
                    payload["minimum_stock"],
                ),
            )
            product_id = cursor.fetchone()[0]
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'CREAR', 'product', %s, jsonb_build_object('sku', %s::text))
                """,
                (actor_id, product_id, payload["sku"]),
            )
            return product_id


def create_product_by_category_name(
    actor_id: int,
    sku: str,
    name: str,
    category_name: str,
    unit: str,
    unit_cost: Any,
    minimum_stock: Any,
) -> int:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM category WHERE name = %s AND active = TRUE",
                ((category_name or "").strip(),),
            )
            row = cursor.fetchone()
    if not row:
        raise ValidationError("Selecciona una categoría válida.")
    return create_product(
        actor_id,
        sku,
        name,
        row[0],
        unit,
        unit_cost,
        minimum_stock,
    )


def update_product(
    actor_id: int,
    product_id: int,
    sku: str,
    name: str,
    category_id: int,
    unit: str,
    unit_cost: Any,
    minimum_stock: Any,
) -> None:
    payload = normalize_product_payload(
        sku, name, category_id, unit, unit_cost, minimum_stock
    )
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute("SELECT id FROM category WHERE id = %s AND active = TRUE", (payload["category_id"],))
            if not cursor.fetchone():
                raise ValidationError("Selecciona una categoría activa.")
            cursor.execute(
                """
                UPDATE product
                SET category_id = %s, sku = %s, name = %s, unit = %s,
                    unit_cost = %s, minimum_stock = %s, updated_at = NOW()
                WHERE id = %s AND active = TRUE
                """,
                (
                    payload["category_id"],
                    payload["sku"],
                    payload["name"],
                    payload["unit"],
                    payload["unit_cost"],
                    payload["minimum_stock"],
                    product_id,
                ),
            )
            if cursor.rowcount != 1:
                raise ValidationError("El producto no existe o está inactivo.")
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id)
                VALUES (%s, 'MODIFICAR', 'product', %s)
                """,
                (actor_id, product_id),
            )


def delete_product(actor_id: int, product_id: int) -> None:
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute(
                "UPDATE product SET active = FALSE, updated_at = NOW() WHERE id = %s AND active = TRUE",
                (product_id,),
            )
            if cursor.rowcount != 1:
                raise ValidationError("El producto no existe o ya fue eliminado.")
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id)
                VALUES (%s, 'ELIMINAR', 'product', %s)
                """,
                (actor_id, product_id),
            )


def register_movement(
    actor_id: int,
    folio: str,
    kind: str,
    source_warehouse_id: int | None,
    target_warehouse_id: int | None,
    items: Iterable[dict[str, Any]],
    notes: str = "",
) -> int:
    normalized_kind = (kind or "").strip().upper()
    if normalized_kind not in {"ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"}:
        raise ValidationError("El tipo de movimiento no es válido.")
    normalized_folio = (folio or "").strip().upper()
    if not normalized_folio or len(normalized_folio) > 30:
        raise ValidationError("El folio es obligatorio y admite hasta 30 caracteres.")
    if normalized_kind == "TRANSFERENCIA":
        if not source_warehouse_id or not target_warehouse_id:
            raise ValidationError("La transferencia requiere almacén origen y destino.")
        if source_warehouse_id == target_warehouse_id:
            raise ValidationError("El almacén origen y destino deben ser diferentes.")
    elif normalized_kind == "ENTRADA" and not target_warehouse_id:
        raise ValidationError("La entrada requiere un almacén destino.")
    elif normalized_kind in {"SALIDA", "AJUSTE"} and not source_warehouse_id:
        raise ValidationError("El movimiento requiere un almacén origen.")

    normalized_items = normalize_movement_items(items)
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador", "Trabajador"))
            cursor.execute(
                """
                INSERT INTO inventory_movement
                    (folio, kind, source_warehouse_id, target_warehouse_id, created_by, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    normalized_folio,
                    normalized_kind,
                    source_warehouse_id,
                    target_warehouse_id,
                    actor_id,
                    notes.strip() or None,
                ),
            )
            movement_id = cursor.fetchone()[0]
            for item in normalized_items:
                cursor.execute(
                    """
                    INSERT INTO inventory_movement_item
                        (movement_id, product_id, quantity, unit_cost)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (movement_id, item.product_id, item.quantity, item.unit_cost),
                )
                if normalized_kind in {"SALIDA", "TRANSFERENCIA", "AJUSTE"}:
                    cursor.execute(
                        "CALL register_stock_change(%s, %s, %s)",
                        (source_warehouse_id, item.product_id, -item.quantity),
                    )
                if normalized_kind in {"ENTRADA", "TRANSFERENCIA"}:
                    cursor.execute(
                        "CALL register_stock_change(%s, %s, %s)",
                        (target_warehouse_id, item.product_id, item.quantity),
                    )
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'REGISTRAR', 'inventory_movement', %s,
                        jsonb_build_object('folio', %s::text, 'tipo', %s::text))
                """,
                (actor_id, movement_id, normalized_folio, normalized_kind),
            )
            return movement_id


def transfer_inventory(
    actor_id: int,
    folio: str,
    source_warehouse_id: int,
    target_warehouse_id: int,
    product_id: int,
    quantity: Any,
) -> None:
    """Transaction process 1: atomically move stock between warehouses."""
    normalized_quantity = _decimal(
        quantity, "La cantidad", allow_zero=False
    )
    with transaction("SERIALIZABLE") as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador", "Trabajador"))
            cursor.execute(
                "CALL sp_transfer_inventory(%s, %s, %s, %s, %s, %s)",
                (
                    actor_id,
                    folio.strip().upper(),
                    source_warehouse_id,
                    target_warehouse_id,
                    product_id,
                    normalized_quantity,
                ),
            )
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, details)
                VALUES (%s, 'TRANSFERIR', 'inventory_balance',
                        jsonb_build_object(
                            'folio', %s::text, 'origen', %s::bigint, 'destino', %s::bigint,
                            'producto', %s::bigint, 'cantidad', %s::numeric))
                """,
                (
                    actor_id,
                    folio.strip().upper(),
                    source_warehouse_id,
                    target_warehouse_id,
                    product_id,
                    normalized_quantity,
                ),
            )


def _reserve_request_items(cursor: Any, request_id: int, warehouse_id: int) -> None:
    """Reserve the request using locked balances; leave unrelated reservations untouched."""
    cursor.execute(
        """
        SELECT ri.product_id, ri.quantity,
               COALESCE(b.quantity, 0), COALESCE(b.reserved_quantity, 0)
        FROM material_request_item ri
        JOIN inventory_balance b
          ON b.product_id = ri.product_id AND b.warehouse_id = %s
        WHERE ri.request_id = %s
        ORDER BY ri.product_id
        FOR UPDATE OF b
        """,
        (warehouse_id, request_id),
    )
    items = cursor.fetchall()
    cursor.execute(
        "SELECT COUNT(*) FROM material_request_item WHERE request_id = %s",
        (request_id,),
    )
    if not items or len(items) != cursor.fetchone()[0]:
        raise ValidationError(
            "Uno o más productos no tienen existencias en el almacén."
        )
    for product_id, requested, quantity, reserved in items:
        if quantity - reserved < requested:
            raise ValidationError(
                f"Existencia insuficiente para el producto {product_id}."
            )
    for product_id, requested, _quantity, _reserved in items:
        cursor.execute(
            """
            UPDATE inventory_balance
            SET reserved_quantity = reserved_quantity + %s,
                updated_at = NOW()
            WHERE warehouse_id = %s AND product_id = %s
            """,
            (requested, warehouse_id, product_id),
        )


def approve_material_request(
    actor_id: int,
    request_id: int,
) -> None:
    """Transaction process 2: lock, validate and approve one request."""
    with transaction("REPEATABLE READ") as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute(
                """
                SELECT status, warehouse_id
                FROM material_request
                WHERE id = %s
                FOR UPDATE
                """,
                (request_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValidationError("La solicitud no existe.")
            if row[0] != "ENVIADA":
                raise ValidationError(
                    "Solo pueden aprobarse solicitudes enviadas."
                )
            _reserve_request_items(cursor, request_id, row[1])
            cursor.execute(
                "CALL sp_approve_request(%s, %s)",
                (request_id, actor_id),
            )
            cursor.execute("UPDATE material_request SET stock_reserved=TRUE WHERE id=%s", (request_id,))
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id)
                VALUES (%s, 'APROBAR', 'material_request', %s)
                """,
                (actor_id, request_id),
            )


def fulfill_material_request(actor_id: int, request_id: int) -> None:
    """Atomically deliver one approved request and deduct its reserved stock."""
    with transaction("SERIALIZABLE") as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador", "Trabajador"))
            cursor.execute(
                """
                SELECT status, warehouse_id, folio, stock_reserved
                FROM material_request
                WHERE id = %s
                FOR UPDATE
                """,
                (request_id,),
            )
            request_row = cursor.fetchone()
            if not request_row:
                raise ValidationError("La solicitud no existe.")
            if request_row[0] not in {"APROBADA", "PREPARACION"}:
                raise ValidationError(
                    "Solo pueden entregarse solicitudes aprobadas."
                )
            if not request_row[3]:
                _reserve_request_items(cursor, request_id, request_row[1])
            cursor.execute(
                """
                SELECT ri.id, ri.product_id, ri.quantity,
                       COALESCE(ri.negotiated_unit_cost, p.unit_cost),
                       COALESCE(b.quantity, 0), COALESCE(b.reserved_quantity, 0)
                FROM material_request_item ri
                JOIN product p ON p.id = ri.product_id
                JOIN inventory_balance b
                  ON b.product_id = ri.product_id AND b.warehouse_id = %s
                WHERE ri.request_id = %s
                ORDER BY ri.product_id
                FOR UPDATE OF b
                """,
                (request_row[1], request_id),
            )
            items = cursor.fetchall()
            cursor.execute(
                "SELECT COUNT(*) FROM material_request_item WHERE request_id = %s",
                (request_id,),
            )
            if not items or len(items) != cursor.fetchone()[0]:
                raise ValidationError(
                    "Uno o más productos ya no tienen existencias en el almacén."
                )
            for _item_id, product_id, requested, _cost, quantity, reserved in items:
                if quantity < requested or reserved < requested:
                    raise ValidationError(
                        f"La reserva del producto {product_id} ya no está disponible."
                    )
            cursor.execute(
                """
                INSERT INTO inventory_movement
                    (folio, kind, source_warehouse_id, created_by, notes, confirmed_at)
                VALUES (%s, 'SALIDA', %s, %s, %s, NOW())
                RETURNING id
                """,
                (
                    f"OUT-{request_row[2]}",
                    request_row[1],
                    actor_id,
                    f"Entrega de solicitud {request_row[2]}",
                ),
            )
            movement_id = cursor.fetchone()[0]
            for item_id, product_id, requested, unit_cost, _quantity, _reserved in items:
                cursor.execute(
                    """
                    INSERT INTO inventory_movement_item
                        (movement_id, product_id, quantity, unit_cost)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (movement_id, product_id, requested, unit_cost),
                )
                cursor.execute(
                    """
                    UPDATE inventory_balance
                    SET quantity = quantity - %s,
                        reserved_quantity = reserved_quantity - %s,
                        updated_at = NOW()
                    WHERE warehouse_id = %s AND product_id = %s
                    """,
                    (requested, requested, request_row[1], product_id),
                )
                cursor.execute(
                    """
                    UPDATE material_request_item
                    SET supplied_quantity = quantity
                    WHERE id = %s
                    """,
                    (item_id,),
                )
            cursor.execute(
                """
                UPDATE material_request
                SET status = 'ENTREGADA', stock_reserved=FALSE, updated_at = NOW()
                WHERE id = %s
                """,
                (request_id,),
            )
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'ENTREGAR', 'material_request', %s,
                        jsonb_build_object('movimiento', %s::bigint))
                """,
                (actor_id, request_id, movement_id),
            )


def start_material_request(actor_id: int, request_id: int) -> None:
    """Move an approved request into warehouse preparation."""
    with transaction("REPEATABLE READ") as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador", "Trabajador"))
            cursor.execute("SELECT status, warehouse_id, stock_reserved FROM material_request WHERE id=%s FOR UPDATE", (request_id,))
            row = cursor.fetchone()
            if not row or row[0] != "APROBADA":
                raise ValidationError("Solo pueden prepararse solicitudes aprobadas.")
            if not row[2]:
                _reserve_request_items(cursor, request_id, row[1])
            cursor.execute(
                """
                UPDATE material_request
                SET status = 'PREPARACION', stock_reserved=TRUE, updated_at = NOW()
                WHERE id = %s AND status = 'APROBADA'
                """,
                (request_id,),
            )
            if cursor.rowcount != 1:
                raise ValidationError(
                    "Solo pueden prepararse solicitudes aprobadas."
                )
            cursor.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id)
                VALUES (%s, 'PREPARAR', 'material_request', %s)
                """,
                (actor_id, request_id),
            )


def cancel_material_request(
    actor_id: int,
    request_id: int,
    reason: str,
    *, own_pending: bool = False, warehouse_rejection: bool = False,
) -> None:
    """Cancel one request and release any inventory reservation."""
    normalized_reason = (reason or "").strip()
    if not normalized_reason:
        raise ValidationError("Indica el motivo de la cancelación.")
    with transaction("REPEATABLE READ") as connection:
        with connection.cursor() as cursor:
            _require_role(
                cursor,
                actor_id,
                ("Administrador", "Trabajador", "Cliente"),
            )
            cursor.execute(
                """
                SELECT status, warehouse_id, stock_reserved, requested_by
                FROM material_request
                WHERE id = %s
                FOR UPDATE
                """,
                (request_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValidationError("La solicitud no existe.")
            if own_pending and (row[0] != "ENVIADA" or row[3] != actor_id):
                raise AuthorizationError("Solo puedes cancelar tus solicitudes pendientes.")
            if warehouse_rejection and row[0] not in {"APROBADA", "PREPARACION"}:
                raise ValidationError("Solo pueden reportarse faltantes de solicitudes aprobadas.")
            if row[0] in {"ENTREGADA", "CANCELADA"}:
                raise ValidationError("La solicitud ya está cerrada.")
            if row[2]:
                cursor.execute(
                    """
                    SELECT product_id, quantity
                    FROM material_request_item
                    WHERE request_id = %s
                    ORDER BY product_id
                    """,
                    (request_id,),
                )
                for product_id, quantity in cursor.fetchall():
                    cursor.execute(
                        """
                        UPDATE inventory_balance
                        SET reserved_quantity = reserved_quantity - %s,
                            updated_at = NOW()
                        WHERE warehouse_id = %s AND product_id = %s
                        """,
                        (quantity, row[1], product_id),
                    )
            cursor.execute(
                "CALL sp_cancel_request(%s, %s, %s)",
                (request_id, actor_id, normalized_reason),
            )
            cursor.execute("UPDATE material_request SET stock_reserved=FALSE WHERE id=%s", (request_id,))




def dashboard_indicators() -> dict[str, Any]:
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    COALESCE(SUM(b.quantity * p.unit_cost), 0),
                    COALESCE(SUM(b.quantity), 0),
                    COUNT(*) FILTER (WHERE b.quantity <= p.minimum_stock),
                    (SELECT COUNT(*) FROM inventory_movement
                     WHERE (created_at AT TIME ZONE 'America/Mexico_City')::date = (CURRENT_TIMESTAMP AT TIME ZONE 'America/Mexico_City')::date)
                FROM inventory_balance AS b
                JOIN product AS p ON p.id = b.product_id
                WHERE p.active = TRUE
                """
            )
            value, units, low_stock, movements_today = cursor.fetchone()
    return {
        "inventory_value": value,
        "available_units": units,
        "low_stock": low_stock,
        "movements_today": movements_today,
    }
