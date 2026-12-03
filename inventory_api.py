"""Same-origin JSON API used by the production React interface."""

from __future__ import annotations

from datetime import date, datetime
import json
from decimal import Decimal
from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from database import DatabaseUnavailable, authenticate_user, transaction
from inventory_service import (
    AuthorizationError,
    ValidationError,
    _require_role,
    approve_material_request,
    cancel_material_request,
    fulfill_material_request,
    start_material_request,
    create_product_by_category_name,
    dashboard_indicators,
    delete_product,
    list_products,
    register_movement,
    update_product,
    transfer_inventory,
)
from report_service import category_chart, inventory_valuation_report, kardex_report, movement_trend_chart, rotation_report, warehouse_chart
from user_service import change_password, create_user, list_users
from catalog_service import catalog_rows, save_catalog, toggle_catalog


router = APIRouter(prefix="/api")


class ClientOrderItemPayload(BaseModel):
    product_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0)


class ClientOrderPayload(BaseModel):
    warehouse: str
    notes: str = ""
    items: list[ClientOrderItemPayload] = Field(min_length=1, max_length=100)


class CancelRequestPayload(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


class TransactionItemPayload(BaseModel):
    product_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0)
    unit_cost: Decimal = Field(ge=0)


class AdminTransactionPayload(BaseModel):
    client_id: int = Field(gt=0)
    warehouse: str
    priority: Literal["BAJA", "MEDIA", "ALTA", "URGENTE"] = "MEDIA"
    notes: str = ""
    items: list[TransactionItemPayload] = Field(min_length=1, max_length=100)


class LoginPayload(BaseModel):
    email: str
    password: str


class UserPayload(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=1, max_length=180)
    role: Literal["Administrador", "Trabajador", "Cliente"]
    warehouse: str | None = None
    password: str = Field(min_length=12, max_length=72)


class PasswordPayload(BaseModel):
    current: str = Field(min_length=1, max_length=72)
    replacement: str = Field(min_length=12, max_length=72)


class SettingsPayload(BaseModel):
    timezone: Literal["America/Mexico_City", "America/Tijuana", "America/Cancun"] | None = None
    request_updates: bool | None = None
    stock_alerts: bool | None = None


class ProcedurePayload(BaseModel):
    operation: Literal["fn_stock_available", "fn_inventory_value", "fn_product_rotation", "sp_transfer_inventory", "sp_approve_request", "sp_cancel_request"]
    product_id: int | None = Field(default=None, gt=0)
    warehouse_id: int | None = Field(default=None, gt=0)
    target_id: int | None = Field(default=None, gt=0)
    request_id: int | None = Field(default=None, gt=0)
    quantity: Decimal | None = Field(default=None, gt=0)
    days: int = Field(default=30, ge=1, le=365)
    reason: str = Field(default="", max_length=300)
    confirm: bool = False


class CatalogPayload(BaseModel):
    code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=160)
    details: str = Field(default="", max_length=240)
    capacity: Decimal | None = Field(default=None, gt=0)


class CatalogStatus(BaseModel):
    active: bool


class TransactionDemoPayload(BaseModel):
    isolation: Literal["READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"]
    outcome: Literal["commit", "rollback"]


class IncidentPayload(BaseModel):
    incident_type: str = Field(min_length=1, max_length=60)
    priority: Literal["BAJA", "MEDIA", "ALTA", "URGENTE"]
    warehouse: str
    sku: str = ""
    description: str = Field(min_length=1, max_length=2000)


class ProfilePayload(BaseModel):
    name: str = Field(min_length=1, max_length=160)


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


@router.put("/auth/password", status_code=204)
def update_password(payload: PasswordPayload, request: Request, user: dict[str, Any] = Depends(_user)):
    try:
        change_password(user["id"], payload.current, payload.replacement)
    except Exception as error:
        raise _api_error(error) from error
    request.session.clear()
    return Response(status_code=204)


@router.get("/settings")
def get_settings(user: dict[str, Any] = Depends(_user)):
    try:
        with transaction() as connection:
            row = connection.execute("SELECT preferences FROM app_user WHERE id=%s AND active", (user["id"],)).fetchone()
            if not row:
                raise AuthorizationError("Cuenta no disponible.")
        return {"preferences": row[0] or {}}
    except Exception as error:
        raise _api_error(error) from error


@router.put("/settings")
def update_settings(payload: SettingsPayload, user: dict[str, Any] = Depends(_user)):
    preferences = payload.model_dump(exclude_none=True)
    try:
        with transaction() as connection:
            row = connection.execute("UPDATE app_user SET preferences=preferences || %s::jsonb, updated_at=NOW() WHERE id=%s AND active RETURNING preferences", (json.dumps(preferences), user["id"])).fetchone()
            if not row:
                raise AuthorizationError("Cuenta no disponible.")
            connection.execute("INSERT INTO audit_log(user_id,action,entity,entity_id) VALUES (%s,'CONFIGURAR','app_user',%s)", (user["id"], user["id"]))
        return {"preferences": row[0]}
    except Exception as error:
        raise _api_error(error) from error


@router.get("/users")
def users(user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        rows = list_users(user["id"])
    except Exception as error:
        raise _api_error(error) from error
    fields = ("id", "name", "email", "role", "warehouse", "active", "last_login_at")
    return [dict(zip(fields, map(_json_value, row))) for row in rows]


@router.get("/audit")
def audit_events(user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        with transaction() as connection:
            rows = connection.execute("""SELECT a.id,a.created_at,COALESCE(u.full_name,'Sistema'),a.action,a.entity,a.entity_id FROM audit_log a LEFT JOIN app_user u ON a.user_id=u.id ORDER BY a.created_at DESC,a.id DESC LIMIT 200""").fetchall()
        return [dict(zip(("id","date","user","action","entity","entity_id"), map(_json_value,row))) for row in rows]
    except Exception as error: raise _api_error(error) from error


@router.get("/profile")
def profile(user: dict[str, Any] = Depends(_user)):
    try:
        with transaction() as connection:
            row = connection.execute("SELECT u.full_name,u.email,r.name,u.created_at,u.last_login_at FROM app_user u JOIN role r ON r.id=u.role_id WHERE u.id=%s AND u.active", (user["id"],)).fetchone()
        if not row: raise AuthorizationError("Cuenta no disponible.")
        return dict(zip(("name","email","role","created_at","last_login_at"),map(_json_value,row)))
    except Exception as error: raise _api_error(error) from error


@router.put("/profile", status_code=204)
def edit_profile(payload: ProfilePayload, request: Request, user: dict[str, Any] = Depends(_user)):
    name=payload.name.strip()
    if not name: raise HTTPException(422,"El nombre es obligatorio.")
    try:
        with transaction() as connection:
            row=connection.execute("UPDATE app_user SET full_name=%s,updated_at=NOW() WHERE id=%s AND active RETURNING id",(name,user["id"])).fetchone()
            if not row: raise AuthorizationError("Cuenta no disponible.")
            connection.execute("INSERT INTO audit_log(user_id,action,entity,entity_id) VALUES (%s,'MODIFICAR','app_user',%s)",(user["id"],user["id"]))
        request.session["user"]={**user,"name":name}
    except Exception as error: raise _api_error(error) from error
    return Response(status_code=204)


@router.get("/incidents")
def incidents(user: dict[str, Any] = Depends(_roles("Administrador","Trabajador"))):
    try:
        with transaction() as connection:
            rows=connection.execute("""SELECT i.id,i.folio,i.incident_type,i.priority,i.status,i.description,w.name,COALESCE(p.sku,''),i.updated_at FROM incident i JOIN warehouse w ON w.id=i.warehouse_id LEFT JOIN product p ON p.id=i.product_id WHERE (%s='Administrador' OR i.reported_by=%s OR i.assigned_to=%s) ORDER BY i.updated_at DESC LIMIT 100""",(user["role"],user["id"],user["id"])).fetchall()
        return [dict(zip(("id","folio","type","priority","status","description","warehouse","sku","updated_at"),map(_json_value,row))) for row in rows]
    except Exception as error: raise _api_error(error) from error


@router.post("/incidents", status_code=201)
def create_incident(payload: IncidentPayload, user: dict[str, Any] = Depends(_roles("Administrador","Trabajador"))):
    try:
        with transaction() as connection:
            with connection.cursor() as cursor:
                _require_role(cursor,user["id"],("Administrador","Trabajador"))
                cursor.execute("SELECT id FROM warehouse WHERE name=%s AND active",(payload.warehouse,)); warehouse=cursor.fetchone()
                if not warehouse or not payload.description.strip(): raise ValidationError("Indica almacén y descripción.")
                product_id=None
                if payload.sku.strip():
                    cursor.execute("SELECT id FROM product WHERE sku=%s AND active",(payload.sku.strip().upper(),)); product=cursor.fetchone()
                    if not product: raise ValidationError("El SKU no existe.")
                    product_id=product[0]
                cursor.execute("INSERT INTO incident (folio,product_id,warehouse_id,reported_by,incident_type,priority,description) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id",(f"INC-{uuid4().hex[:10].upper()}",product_id,warehouse[0],user["id"],payload.incident_type,payload.priority,payload.description.strip())); incident_id=cursor.fetchone()[0]
                cursor.execute("INSERT INTO audit_log(user_id,action,entity,entity_id) VALUES (%s,'CREAR','incident',%s)",(user["id"],incident_id))
        return {"id":incident_id}
    except Exception as error: raise _api_error(error) from error


@router.get("/catalogs/{kind}")
def catalogs(kind: Literal["categories", "warehouses", "suppliers"], user: dict[str, Any] = Depends(_roles("Administrador"))):
    try: rows = catalog_rows(user["id"], kind)
    except Exception as error: raise _api_error(error) from error
    fields = ("id", "code", "name", "details", "active", "updated_at", "capacity")
    return [dict(zip(fields, map(_json_value, row))) for row in rows]


@router.post("/catalogs/{kind}", status_code=201)
@router.put("/catalogs/{kind}/{record_id}")
def update_catalog(kind: Literal["categories", "warehouses", "suppliers"], payload: CatalogPayload,
                   record_id: int | None = None, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try: return {"id": save_catalog(user["id"], kind, payload.code, payload.name, payload.details, payload.capacity, record_id)}
    except Exception as error:
        if getattr(error, "sqlstate", None) == "23505": raise HTTPException(409, "El código o nombre ya existe.") from error
        raise _api_error(error) from error


@router.patch("/catalogs/{kind}/{record_id}", status_code=204)
def change_catalog_status(kind: Literal["categories", "warehouses", "suppliers"], record_id: int,
                          payload: CatalogStatus, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try: toggle_catalog(user["id"], kind, record_id, payload.active)
    except Exception as error: raise _api_error(error) from error
    return Response(status_code=204)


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
        categories = category_chart()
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
        "categories": [{"name": row[0], "value": _json_value(row[1])} for row in categories],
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


@router.get("/reports")
def reports(kind: Literal["valuation", "kardex", "rotation"], start: date | None = None,
            end: date | None = None, sku: str = "", warehouse: str = "", days: int = 30,
            user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        if kind == "valuation":
            warehouse_id = None
            if warehouse:
                with transaction() as connection:
                    row = connection.execute("SELECT id FROM warehouse WHERE name = %s AND active", (warehouse,)).fetchone()
                if not row:
                    raise ValidationError("Almacén no válido.")
                warehouse_id = row[0]
            headings = ["Almacén", "Categoría", "Unidades", "Valor"]
            rows = inventory_valuation_report(warehouse_id)
        elif kind == "kardex":
            if not start or not end or start > end:
                raise ValidationError("Indica un periodo válido.")
            headings = ["Folio", "Fecha", "Tipo", "Origen", "Destino", "SKU", "Producto", "Cantidad", "Costo", "Importe"]
            rows = kardex_report(sku, start, end)
        else:
            if not 1 <= days <= 365:
                raise ValidationError("El periodo debe estar entre 1 y 365 días.")
            headings = ["SKU", "Producto", "Almacén", "Cantidad", "Rotación", "Estado"]
            rows = rotation_report(days)
    except Exception as error:
        raise _api_error(error) from error
    return {"headers": headings, "rows": [[_json_value(cell) for cell in row] for row in rows]}


@router.post("/procedures")
def execute_procedure(payload: ProcedurePayload, user: dict[str, Any] = Depends(_roles("Administrador"))):
    op = payload.operation
    try:
        if op.startswith("fn_"):
            with transaction() as connection:
                if op == "fn_stock_available":
                    if not payload.product_id or not payload.warehouse_id: raise ValidationError("Indica producto y almacén.")
                    row = connection.execute("SELECT fn_stock_available(%s, %s)", (payload.warehouse_id, payload.product_id)).fetchone()
                elif op == "fn_inventory_value":
                    row = connection.execute("SELECT fn_inventory_value(%s)", (payload.warehouse_id,)).fetchone()
                else:
                    if not payload.product_id: raise ValidationError("Indica el producto.")
                    row = connection.execute("SELECT fn_product_rotation(%s, %s)", (payload.product_id, payload.days)).fetchone()
            return {"result": _json_value(row[0]) if row else None}
        if not payload.confirm:
            raise ValidationError("Confirma la operación que modifica datos.")
        if op == "sp_transfer_inventory":
            if not all((payload.product_id, payload.warehouse_id, payload.target_id, payload.quantity)) or payload.warehouse_id == payload.target_id:
                raise ValidationError("Indica producto, origen, destino distinto y cantidad.")
            transfer_inventory(user["id"], f"TRF-{uuid4().hex[:10].upper()}", payload.warehouse_id, payload.target_id, payload.product_id, payload.quantity)
        elif op == "sp_approve_request":
            if not payload.request_id: raise ValidationError("Indica el ID de solicitud.")
            approve_material_request(user["id"], payload.request_id)
        else:
            if not payload.request_id or not payload.reason.strip(): raise ValidationError("Indica la solicitud y el motivo.")
            cancel_material_request(user["id"], payload.request_id, payload.reason.strip())
        return {"result": "Operación confirmada en PostgreSQL."}
    except Exception as error:
        raise _api_error(error) from error


@router.get("/transactions")
def transaction_overview(user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        with transaction() as connection:
            overview = connection.execute("SELECT count(*), count(*) FILTER (WHERE (created_at AT TIME ZONE 'America/Mexico_City')::date = (now() AT TIME ZONE 'America/Mexico_City')::date) FROM inventory_movement").fetchone()
            rows = connection.execute("""SELECT r.id,r.folio,r.status,w.name,u.full_name FROM material_request r JOIN warehouse w ON w.id=r.warehouse_id JOIN app_user u ON u.id=r.requested_by WHERE r.status='ENVIADA' ORDER BY r.created_at DESC LIMIT 100""").fetchall()
        return {"movements": overview[0], "today": overview[1], "pending": [dict(zip(("id","folio","status","warehouse","user"), row)) for row in rows]}
    except Exception as error: raise _api_error(error) from error


@router.post("/transactions/demo")
def transaction_demo(payload: TransactionDemoPayload, user: dict[str, Any] = Depends(_roles("Administrador"))):
    try:
        with transaction(payload.isolation) as connection:
            with connection.cursor() as cursor:
                _require_role(cursor, user["id"], ("Administrador",))
                cursor.execute("CREATE TEMP TABLE qa_transaction_demo (quantity integer) ON COMMIT DROP")
                cursor.execute("INSERT INTO qa_transaction_demo VALUES (10)")
                cursor.execute("SAVEPOINT demo_change")
                cursor.execute("UPDATE qa_transaction_demo SET quantity=quantity+5")
                if payload.outcome == "rollback": cursor.execute("ROLLBACK TO SAVEPOINT demo_change")
                else: cursor.execute("RELEASE SAVEPOINT demo_change")
                cursor.execute("SELECT quantity FROM qa_transaction_demo")
                quantity = cursor.fetchone()[0]
                cursor.execute("SHOW transaction_isolation")
                isolation = cursor.fetchone()[0]
        return {"before": 10, "after": quantity, "isolation": isolation, "outcome": payload.outcome, "temporary": True}
    except Exception as error: raise _api_error(error) from error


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


@router.get("/requests/options")
def request_options(user: dict[str, Any] = Depends(_roles("Cliente"))):
    del user
    try:
        with transaction() as connection:
            warehouses = connection.execute(
                "SELECT id, name FROM warehouse WHERE active = TRUE ORDER BY name"
            ).fetchall()
            products = connection.execute(
                """
                SELECT p.id, p.sku, p.name, p.unit
                FROM product p
                WHERE p.active = TRUE
                ORDER BY p.name
                LIMIT 500
                """
            ).fetchall()
            balances = connection.execute(
                """
                SELECT b.product_id, w.name,
                       b.quantity - b.reserved_quantity
                FROM inventory_balance b
                JOIN warehouse w ON w.id = b.warehouse_id
                WHERE w.active = TRUE
                """
            ).fetchall()
            availability: dict[int, dict[str, Any]] = {}
            for product_id, warehouse_name, quantity in balances:
                availability.setdefault(product_id, {})[warehouse_name] = _json_value(
                    quantity
                )
    except Exception as error:
        raise _api_error(error) from error
    return {
        "warehouses": [{"id": row[0], "name": row[1]} for row in warehouses],
        "products": [
            {
                "id": row[0],
                "sku": row[1],
                "name": row[2],
                "unit": row[3],
                "availability": availability.get(row[0], {}),
            }
            for row in products
        ],
    }


@router.post("/requests/orders", status_code=201)
def create_client_order(
    payload: ClientOrderPayload,
    user: dict[str, Any] = Depends(_roles("Cliente")),
):
    try:
        with transaction() as connection:
            warehouse = connection.execute(
                "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                (payload.warehouse,),
            ).fetchone()
            if not warehouse:
                raise ValidationError("Selecciona un almacén válido.")
            _validate_transaction_items(connection, warehouse[0], payload.items)
            request_id, folio = connection.execute(
                """
                INSERT INTO material_request
                    (folio, requested_by, warehouse_id, status, priority, notes)
                VALUES (%s, %s, %s, 'ENVIADA', 'MEDIA', %s)
                RETURNING id, folio
                """,
                (
                    f"REQ-{uuid4().hex[:10].upper()}",
                    user["id"],
                    warehouse[0],
                    payload.notes.strip() or None,
                ),
            ).fetchone()
            for item in payload.items:
                unit_cost = connection.execute(
                    "SELECT unit_cost FROM product WHERE id = %s AND active = TRUE",
                    (item.product_id,),
                ).fetchone()[0]
                connection.execute(
                    """
                    INSERT INTO material_request_item
                        (request_id, product_id, quantity, negotiated_unit_cost)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (request_id, item.product_id, item.quantity, unit_cost),
                )
            connection.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'SOLICITAR', 'material_request', %s,
                        jsonb_build_object('folio', %s::text, 'articulos', %s::integer))
                """,
                (user["id"], request_id, folio, len(payload.items)),
            )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": request_id, "folio": folio}


@router.get("/transactions/options")
def transaction_options(
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    del user
    try:
        with transaction() as connection:
            clients = connection.execute(
                """
                SELECT u.id, u.full_name, u.email
                FROM app_user u
                JOIN role r ON r.id = u.role_id
                WHERE u.active = TRUE AND r.name = 'Cliente'
                ORDER BY u.full_name
                """
            ).fetchall()
            warehouses = connection.execute(
                "SELECT id, name FROM warehouse WHERE active = TRUE ORDER BY name"
            ).fetchall()
            products = connection.execute(
                """
                SELECT p.id, p.sku, p.name, p.unit, p.unit_cost
                FROM product p
                WHERE p.active = TRUE
                ORDER BY p.name
                LIMIT 500
                """
            ).fetchall()
            balances = connection.execute(
                """
                SELECT b.product_id, w.name,
                       b.quantity - b.reserved_quantity
                FROM inventory_balance b
                JOIN warehouse w ON w.id = b.warehouse_id
                WHERE w.active = TRUE
                """
            ).fetchall()
            availability: dict[int, dict[str, Any]] = {}
            for product_id, warehouse_name, quantity in balances:
                availability.setdefault(product_id, {})[warehouse_name] = _json_value(
                    quantity
                )
    except Exception as error:
        raise _api_error(error) from error
    return {
        "clients": [
            {"id": row[0], "name": row[1], "email": row[2]} for row in clients
        ],
        "warehouses": [{"id": row[0], "name": row[1]} for row in warehouses],
        "products": [
            {
                "id": row[0],
                "sku": row[1],
                "name": row[2],
                "unit": row[3],
                "unit_cost": _json_value(row[4]),
                "availability": availability.get(row[0], {}),
            }
            for row in products
        ],
    }


def _validate_transaction_items(
    connection: Any,
    warehouse_id: int,
    items: list[TransactionItemPayload],
) -> None:
    product_ids = [item.product_id for item in items]
    if len(product_ids) != len(set(product_ids)):
        raise ValidationError("Cada producto solo puede aparecer una vez.")
    for item in items:
        row = connection.execute(
            """
            SELECT p.active, COALESCE(b.quantity - b.reserved_quantity, 0)
            FROM product p
            LEFT JOIN inventory_balance b
              ON b.product_id = p.id AND b.warehouse_id = %s
            WHERE p.id = %s
            """,
            (warehouse_id, item.product_id),
        ).fetchone()
        if not row or not row[0]:
            raise ValidationError("Uno de los productos ya no está disponible.")
        if row[1] < item.quantity:
            raise ValidationError(
                f"Stock insuficiente para el producto {item.product_id}."
            )


@router.post("/transactions/requests", status_code=201)
def create_admin_transaction(
    payload: AdminTransactionPayload,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        with transaction() as connection:
            client = connection.execute(
                """
                SELECT u.id
                FROM app_user u JOIN role r ON r.id = u.role_id
                WHERE u.id = %s AND u.active = TRUE AND r.name = 'Cliente'
                """,
                (payload.client_id,),
            ).fetchone()
            warehouse = connection.execute(
                "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                (payload.warehouse,),
            ).fetchone()
            if not client or not warehouse:
                raise ValidationError("Selecciona un cliente y almacén válidos.")
            _validate_transaction_items(connection, warehouse[0], payload.items)
            request_id, folio = connection.execute(
                """
                INSERT INTO material_request
                    (folio, requested_by, warehouse_id, status, priority, notes)
                VALUES (%s, %s, %s, 'ENVIADA', %s, %s)
                RETURNING id, folio
                """,
                (
                    f"REQ-{uuid4().hex[:10].upper()}",
                    payload.client_id,
                    warehouse[0],
                    payload.priority,
                    payload.notes.strip() or None,
                ),
            ).fetchone()
            for item in payload.items:
                connection.execute(
                    """
                    INSERT INTO material_request_item
                        (request_id, product_id, quantity, negotiated_unit_cost)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (request_id, item.product_id, item.quantity, item.unit_cost),
                )
            connection.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id, details)
                VALUES (%s, 'CREAR_ORDEN', 'material_request', %s,
                        jsonb_build_object('folio', %s::text, 'cliente', %s::bigint))
                """,
                (user["id"], request_id, folio, payload.client_id),
            )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": request_id, "folio": folio}


@router.put("/transactions/requests/{request_id}")
def update_admin_transaction(
    request_id: int,
    payload: AdminTransactionPayload,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        with transaction("REPEATABLE READ") as connection:
            request_row = connection.execute(
                """
                SELECT status FROM material_request
                WHERE id = %s
                FOR UPDATE
                """,
                (request_id,),
            ).fetchone()
            if not request_row:
                raise ValidationError("La solicitud no existe.")
            if request_row[0] != "ENVIADA":
                raise ValidationError(
                    "Solo pueden editarse órdenes pendientes de aprobación."
                )
            client = connection.execute(
                """
                SELECT u.id
                FROM app_user u JOIN role r ON r.id = u.role_id
                WHERE u.id = %s AND u.active = TRUE AND r.name = 'Cliente'
                """,
                (payload.client_id,),
            ).fetchone()
            warehouse = connection.execute(
                "SELECT id FROM warehouse WHERE name = %s AND active = TRUE",
                (payload.warehouse,),
            ).fetchone()
            if not client or not warehouse:
                raise ValidationError("Selecciona un cliente y almacén válidos.")
            _validate_transaction_items(connection, warehouse[0], payload.items)
            connection.execute(
                """
                UPDATE material_request
                SET requested_by = %s, warehouse_id = %s, priority = %s,
                    notes = %s, updated_at = NOW()
                WHERE id = %s
                """,
                (
                    payload.client_id,
                    warehouse[0],
                    payload.priority,
                    payload.notes.strip() or None,
                    request_id,
                ),
            )
            connection.execute(
                "DELETE FROM material_request_item WHERE request_id = %s",
                (request_id,),
            )
            for item in payload.items:
                connection.execute(
                    """
                    INSERT INTO material_request_item
                        (request_id, product_id, quantity, negotiated_unit_cost)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (request_id, item.product_id, item.quantity, item.unit_cost),
                )
            connection.execute(
                """
                INSERT INTO audit_log (user_id, action, entity, entity_id)
                VALUES (%s, 'EDITAR_ORDEN', 'material_request', %s)
                """,
                (user["id"], request_id),
            )
    except Exception as error:
        raise _api_error(error) from error
    return {"id": request_id}


@router.get("/transactions/summary")
def request_summary(user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador"))):
    try:
        with transaction() as connection:
            rows = connection.execute("SELECT status,count(*) FROM material_request GROUP BY status").fetchall()
        return {status: count for status, count in rows}
    except Exception as error:
        raise _api_error(error) from error


@router.get("/transactions/requests")
def transaction_requests(
    user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador")),
):
    del user
    try:
        with transaction() as connection:
            requests = connection.execute(
                """
                SELECT r.id, r.folio, r.status, r.priority, u.full_name,
                       w.name, r.notes, r.created_at, r.updated_at, r.requested_by
                FROM material_request r
                JOIN app_user u ON u.id = r.requested_by
                JOIN warehouse w ON w.id = r.warehouse_id
                ORDER BY
                    CASE r.status
                      WHEN 'ENVIADA' THEN 0
                      WHEN 'APROBADA' THEN 1
                      WHEN 'PREPARACION' THEN 2
                      ELSE 3
                    END,
                    r.created_at DESC
                LIMIT 100
                """
            ).fetchall()
            result = []
            for row in requests:
                items = connection.execute(
                    """
                    SELECT p.id, p.sku, p.name, p.unit, ri.quantity,
                           ri.supplied_quantity,
                           COALESCE(b.quantity - b.reserved_quantity, 0),
                           COALESCE(ri.negotiated_unit_cost, p.unit_cost)
                    FROM material_request_item ri
                    JOIN product p ON p.id = ri.product_id
                    LEFT JOIN inventory_balance b
                      ON b.product_id = p.id AND b.warehouse_id = (
                        SELECT warehouse_id FROM material_request WHERE id = %s
                      )
                    WHERE ri.request_id = %s
                    ORDER BY p.name
                    """,
                    (row[0], row[0]),
                ).fetchall()
                result.append(
                    {
                        "id": row[0],
                        "folio": row[1],
                        "status": row[2],
                        "priority": row[3],
                        "requester": row[4],
                        "warehouse": row[5],
                        "notes": row[6] or "",
                        "created_at": _json_value(row[7]),
                        "updated_at": _json_value(row[8]),
                        "client_id": row[9],
                        "items": [
                            {
                                "product_id": item[0],
                                "sku": item[1],
                                "name": item[2],
                                "unit": item[3],
                                "quantity": _json_value(item[4]),
                                "supplied_quantity": _json_value(item[5]),
                                "available": _json_value(item[6]),
                                "unit_cost": _json_value(item[7]),
                            }
                            for item in items
                        ],
                    }
                )
    except Exception as error:
        raise _api_error(error) from error
    return result


@router.post("/transactions/requests/{request_id}/approve", status_code=204)
def approve_request(
    request_id: int,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        approve_material_request(user["id"], request_id)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.post("/transactions/requests/{request_id}/deliver", status_code=204)
def deliver_request(
    request_id: int,
    user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador")),
):
    try:
        fulfill_material_request(user["id"], request_id)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.post("/transactions/requests/{request_id}/process", status_code=204)
def process_request(
    request_id: int,
    user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador")),
):
    try:
        start_material_request(user["id"], request_id)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.post("/transactions/requests/{request_id}/cancel", status_code=204)
def cancel_request(
    request_id: int,
    payload: CancelRequestPayload,
    user: dict[str, Any] = Depends(_roles("Administrador")),
):
    try:
        cancel_material_request(user["id"], request_id, payload.reason)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.post("/transactions/requests/{request_id}/no-stock", status_code=204)
def reject_request_for_stock(
    request_id: int,
    payload: CancelRequestPayload,
    user: dict[str, Any] = Depends(_roles("Administrador", "Trabajador")),
):
    try:
        cancel_material_request(
            user["id"],
            request_id,
            f"Sin stock: {payload.reason}",
            warehouse_rejection=True,
        )
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.post("/requests/{request_id}/cancel", status_code=204)
def cancel_own_request(
    request_id: int,
    payload: CancelRequestPayload,
    user: dict[str, Any] = Depends(_roles("Cliente")),
):
    try:
        cancel_material_request(user["id"], request_id, payload.reason, own_pending=True)
    except Exception as error:
        raise _api_error(error) from error
    return Response(status_code=204)


@router.get("/requests/{request_id}")
def request_detail(request_id: int, user: dict[str, Any] = Depends(_user)):
    try:
        with transaction() as connection:
            header=connection.execute("SELECT folio,status,notes FROM material_request WHERE id=%s AND (%s<>'Cliente' OR requested_by=%s)",(request_id,user["role"],user["id"])).fetchone()
            if not header: raise ValidationError("Solicitud no disponible.")
            rows=connection.execute("SELECT p.sku,p.name,i.quantity,i.supplied_quantity FROM material_request_item i JOIN product p ON p.id=i.product_id WHERE i.request_id=%s",(request_id,)).fetchall()
        return {"folio":header[0],"status":header[1],"notes":header[2],"items":[dict(zip(("sku","name","quantity","supplied"),map(_json_value,row))) for row in rows]}
    except Exception as error: raise _api_error(error) from error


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
