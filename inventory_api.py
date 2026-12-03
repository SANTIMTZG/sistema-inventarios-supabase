"""Same-origin JSON API used by the production React interface."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from database import DatabaseUnavailable, authenticate_user, transaction
from inventory_service import (
    AuthorizationError,
    ValidationError,
    create_product_by_category_name,
    dashboard_indicators,
    delete_product,
    list_products,
    register_movement,
    update_product,
)
from report_service import movement_trend_chart, warehouse_chart
from user_service import create_user, list_users


router = APIRouter(prefix="/api")


class LoginPayload(BaseModel):
    email: str
    password: str


class UserPayload(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=1, max_length=180)
    role: Literal["Administrador", "Trabajador", "Cliente"]
    warehouse: str | None = None
    password: str = Field(min_length=12, max_length=72)


class ProductPayload(BaseModel):
    sku: str
    name: str
    category: str
    stock: Decimal = Field(ge=0)


class ProductEditPayload(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=160)
    category_id: int = Field(gt=0)
    unit: str = Field(min_length=1, max_length=30)
    unit_cost: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    minimum_stock: Decimal = Field(ge=0, max_digits=14, decimal_places=2)


class MovementPayload(BaseModel):
    kind: Literal["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"]
    warehouse: str
    target_warehouse: str | None = None
    product: str
    quantity: Decimal = Field(gt=0)
    notes: str = ""


class RequestPayload(BaseModel):
    warehouse: str = "Central"
    product: str
    quantity: Decimal = Field(gt=0)
    notes: str = ""


def _json_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def _user(request: Request) -> dict[str, Any]:
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return user


def _roles(*allowed: str):
    def dependency(user: dict[str, Any] = Depends(_user)) -> dict[str, Any]:
        if user["role"] not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
        return user

    return dependency


def _api_error(error: Exception) -> HTTPException:
    if isinstance(error, DatabaseUnavailable):
        return HTTPException(status_code=503, detail=str(error))
    if isinstance(error, AuthorizationError):
        return HTTPException(status_code=403, detail=str(error))
    if isinstance(error, ValidationError):
        return HTTPException(status_code=422, detail=str(error))
    return HTTPException(status_code=500, detail="No fue posible completar la operación.")


@router.post("/auth/login")
def login(payload: LoginPayload, request: Request):
    try:
        account = authenticate_user(payload.email.strip().lower(), payload.password)
    except Exception as error:
        raise _api_error(error) from error
    if not account:
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos.")
    request.session.clear()
    request.session["user"] = {
        "id": int(account["id"]),
        "name": account["name"],
        "role": account["role"],
    }
    return request.session["user"]


@router.get("/auth/me")
def me(user: dict[str, Any] = Depends(_user)):
    return user


@router.post("/auth/logout", status_code=204)
def logout(request: Request):
    request.session.clear()
    return Response(status_code=204)


@router.get("/users")
def users(user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        rows = list_users(user["id"])
    except Exception as error:
        raise _api_error(error) from error
    fields = ("id", "name", "email", "role", "warehouse", "active", "last_login_at")
    return [dict(zip(fields, map(_json_value, row))) for row in rows]


@router.post("/users", status_code=201)
def register_user(payload: UserPayload, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        return {"id": create_user(user["id"], payload.name, payload.email, payload.role, payload.warehouse, payload.password)}
    except Exception as error:
        if getattr(error, "sqlstate", None) == "23505":
            raise HTTPException(status_code=409, detail="Ya existe una cuenta con ese correo.") from error
        raise _api_error(error) from error


@router.get("/products")
def products(
    search: str = "",
    warehouse_id: int | None = None,
    user: dict[str, Any] = Depends(_user),
):
    del user
    try:
        rows = list_products(search=search, warehouse_id=warehouse_id)
    except Exception as error:
        raise _api_error(error) from error
    return [
        {
            "id": row[0],
            "sku": row[1],
            "name": row[2],
            "category": row[3],
            "warehouse": row[4],
            "quantity": _json_value(row[5]),
            "unit": row[6],
            "unit_cost": _json_value(row[7]),
            "status": row[8],
        }
        for row in rows
    ]


@router.post("/products", status_code=201)
def create_product(
    payload: ProductPayload,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        product_id = create_product_by_category_name(
            user["id"],
            payload.sku,
            payload.name,
            payload.category,
            "Pieza",
            0,
            0,
        )
        if payload.stock:
            with transaction() as connection:
                warehouse = connection.execute(
                    "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                    ("Central",),
                ).fetchone()
            if warehouse:
                register_movement(
                    user["id"],
                    f"INI-{uuid4().hex[:10].upper()}",
                    "ENTRADA",
                    None,
                    warehouse[0],
                    [{"product_id": product_id, "quantity": payload.stock, "unit_cost": 0}],
                    "Existencia inicial desde la interfaz",
                )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": product_id}


@router.get("/products/{product_id}/edit")
def product_for_edit(product_id: int, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        with transaction() as connection:
            row = connection.execute(
                "SELECT id, sku, name, category_id, unit, unit_cost, minimum_stock FROM product WHERE id = %s AND active = TRUE",
                (product_id,),
            ).fetchone()
            if not row:
                raise ValidationError("El producto no existe o está inactivo.")
            categories = connection.execute("SELECT id, name FROM category WHERE active = TRUE ORDER BY name").fetchall()
    except Exception as error:
        raise _api_error(error) from error
    fields = ("id", "sku", "name", "category_id", "unit", "unit_cost", "minimum_stock")
    return {"product": dict(zip(fields, map(_json_value, row))),
            "categories": [{"id": item[0], "name": item[1]} for item in categories]}


@router.put("/products/{product_id}", status_code=204)
def edit_product(product_id: int, payload: ProductEditPayload, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        update_product(user["id"], product_id, payload.sku, payload.name,
                       payload.category_id, payload.unit, payload.unit_cost, payload.minimum_stock)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.delete("/products/{product_id}", status_code=204)
def remove_product(
    product_id: int,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        delete_product(user["id"], product_id)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.get("/movements")
def movements(user: dict[str, Any] = Depends(_user)):
    del user
    try:
        with transaction() as connection:
            rows = connection.execute(
                """
                SELECT m.kind, m.folio, COALESCE(m.notes, p.name),
                       COALESCE(tw.name, sw.name), mi.quantity, u.full_name,
                       m.created_at
                FROM inventory_movement m
                JOIN inventory_movement_item mi ON mi.movement_id = m.id
                JOIN product p ON p.id = mi.product_id
                JOIN app_user u ON u.id = m.created_by
                LEFT JOIN warehouse sw ON sw.id = m.source_warehouse_id
                LEFT JOIN warehouse tw ON tw.id = m.target_warehouse_id
                ORDER BY m.created_at DESC, m.id DESC
                LIMIT 100
                """
            ).fetchall()
    except Exception as error:
        raise _api_error(error) from error
    return [
        {
            "kind": row[0],
            "folio": row[1],
            "concept": row[2],
            "warehouse": row[3],
            "quantity": _json_value(row[4]),
            "owner": row[5],
            "created_at": _json_value(row[6]),
        }
        for row in rows
    ]


@router.post("/movements", status_code=201)
def create_movement(
    payload: MovementPayload,
    user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador")),
):
    try:
        with transaction() as connection:
            warehouse = connection.execute(
                "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                (payload.warehouse,),
            ).fetchone()
            product = connection.execute(
                """
                SELECT id, unit_cost FROM product
                WHERE active = TRUE AND (sku = %s OR name ILIKE %s)
                ORDER BY CASE WHEN sku = %s THEN 0 ELSE 1 END
                LIMIT 1
                """,
                (
                    payload.product.strip().upper(),
                    f"%{payload.product.strip()}%",
                    payload.product.strip().upper(),
                ),
            ).fetchone()
            target_warehouse = (
                connection.execute(
                    "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                    (payload.target_warehouse,),
                ).fetchone()
                if payload.target_warehouse
                else None
            )
        if not warehouse or not product:
            raise ValidationError("Selecciona un almacén y producto válidos.")
        source = warehouse[0] if payload.kind in {"SALIDA", "AJUSTE", "TRANSFERENCIA"} else None
        target = warehouse[0] if payload.kind == "ENTRADA" else None
        if payload.kind == "TRANSFERENCIA":
            if not target_warehouse:
                raise ValidationError("Indica un almacén destino válido.")
            target = target_warehouse[0]
        movement_id = register_movement(
            user["id"],
            f"{payload.kind[:3]}-{uuid4().hex[:10].upper()}",
            payload.kind,
            source,
            target,
            [
                {
                    "product_id": product[0],
                    "quantity": payload.quantity,
                    "unit_cost": product[1],
                }
            ],
            payload.notes or payload.product,
        )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": movement_id}


@router.get("/dashboard")
def dashboard(user: dict[str, Any] = Depends(_user)):
    del user
    try:
        indicators = dashboard_indicators()
        warehouses = warehouse_chart()
        trend = movement_trend_chart(365)
        with transaction() as connection:
            low_stock = connection.execute(
                """
                SELECT p.name, p.sku, w.name, b.quantity, p.minimum_stock
                FROM inventory_balance b
                JOIN product p ON p.id = b.product_id
                JOIN warehouse w ON w.id = b.warehouse_id
                WHERE p.active = TRUE AND b.quantity <= p.minimum_stock
                ORDER BY b.quantity / NULLIF(p.minimum_stock, 0) NULLS FIRST
                LIMIT 3
                """
            ).fetchall()
            recent = connection.execute(
                """
                SELECT m.kind, m.folio, COALESCE(m.notes, p.name),
                       mi.quantity, m.created_at
                FROM inventory_movement m
                JOIN inventory_movement_item mi ON mi.movement_id = m.id
                JOIN product p ON p.id = mi.product_id
                ORDER BY m.created_at DESC LIMIT 3
                """
            ).fetchall()
    except Exception as error:
        raise _api_error(error) from error
    return {
        "indicators": {key: _json_value(value) for key, value in indicators.items()},
        "warehouses": [
            {"name": row[0], "units": _json_value(row[1]), "value": _json_value(row[2])}
            for row in warehouses
        ],
        "trend": [
            {"date": _json_value(row[0]), "kind": row[1], "quantity": _json_value(row[2])}
            for row in trend
        ],
        "low_stock": [
            {
                "name": row[0],
                "sku": row[1],
                "warehouse": row[2],
                "quantity": _json_value(row[3]),
                "minimum": _json_value(row[4]),
            }
            for row in low_stock
        ],
        "recent_movements": [
            {
                "kind": row[0],
                "folio": row[1],
                "concept": row[2],
                "quantity": _json_value(row[3]),
                "created_at": _json_value(row[4]),
            }
            for row in recent
        ],
    }


@router.get("/requests")
def requests(user: dict[str, Any] = Depends(_user)):
    try:
        with transaction() as connection:
            rows = connection.execute(
                """
                SELECT r.id, r.folio, r.status, r.created_at, r.updated_at,
                       w.name, COUNT(ri.id), COALESCE(SUM(ri.quantity), 0)
                FROM material_request r
                JOIN warehouse w ON w.id = r.warehouse_id
                LEFT JOIN material_request_item ri ON ri.request_id = r.id
                WHERE (%s <> 'Cliente' OR r.requested_by = %s)
                GROUP BY r.id, w.name
                ORDER BY r.created_at DESC
                LIMIT 100
                """,
                (user["role"], user["id"]),
            ).fetchall()
    except Exception as error:
        raise _api_error(error) from error
    return [
        {
            "id": row[0],
            "folio": row[1],
            "status": row[2],
            "created_at": _json_value(row[3]),
            "updated_at": _json_value(row[4]),
            "warehouse": row[5],
            "items": row[6],
            "quantity": _json_value(row[7]),
        }
        for row in rows
    ]


@router.post("/requests", status_code=201)
def create_request(
    payload: RequestPayload,
    user: dict[str, Any] = Depends(_roles("Cliente", "Administrador")),
):
    try:
        with transaction() as connection:
            warehouse = connection.execute(
                "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                (payload.warehouse,),
            ).fetchone()
            product = connection.execute(
                """
                SELECT id FROM product
                WHERE active = TRUE AND (sku = %s OR name = %s)
                LIMIT 1
                """,
                (payload.product.strip().upper(), payload.product.strip()),
            ).fetchone()
            if not warehouse or not product:
                raise ValidationError("Selecciona un almacén y producto válidos.")
            request_id, folio = connection.execute(
                """
                INSERT INTO material_request
                    (folio, requested_by, warehouse_id, status, notes)
                VALUES (%s, %s, %s, 'ENVIADA', %s)
                RETURNING id, folio
                """,
                (
                    f"REQ-{uuid4().hex[:10].upper()}",
                    user["id"],
                    warehouse[0],
                    payload.notes.strip() or None,
                ),
            ).fetchone()
            connection.execute(
                """
                INSERT INTO material_request_item (request_id, product_id, quantity)
                VALUES (%s, %s, %s)
                """,
                (request_id, product[0], payload.quantity),
            )
            connection.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'SOLICITAR', 'material_request', %s,
                        jsonb_build_object('folio', %s::text))
                """,
                (user["id"], request_id, folio),
            )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": request_id, "folio": folio}
