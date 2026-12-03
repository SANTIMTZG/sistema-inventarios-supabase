"""Catalog administration with fixed SQL statements and logical deactivation."""
from database import transaction
from inventory_service import ValidationError, _require_role

CATALOGS = {
    "categories": ("category", "name", "description", "SELECT count(*) FROM product WHERE category_id = %s AND active"),
    "warehouses": ("warehouse", "name", "address", "SELECT count(*) FROM inventory_balance WHERE warehouse_id = %s AND quantity > 0"),
    "suppliers": ("supplier", "business_name", "email", "SELECT count(*) FROM product WHERE supplier_id = %s AND active"),
}


def catalog_rows(actor, kind):
    table, name, extra, _ = CATALOGS[kind]
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor, ("Administrador",))
            capacity = "capacity" if kind == "warehouses" else "NULL"
            cursor.execute(f"SELECT id, code, {name}, {extra}, active, updated_at, {capacity} FROM {table} ORDER BY {name}")
            return cursor.fetchall()


def save_catalog(actor, kind, code, name, details, capacity, record_id=None):
    table, name_column, extra, _ = CATALOGS[kind]
    code, name = code.strip().upper(), name.strip()
    if not code or len(code) > 20 or not name or len(name) > (160 if kind == "suppliers" else 100):
        raise ValidationError("Completa un código y nombre válidos.")
    if kind == "warehouses" and (not capacity or capacity <= 0):
        raise ValidationError("La capacidad debe ser mayor a cero.")
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor, ("Administrador",))
            columns = f"code,{name_column},{extra}" + (",capacity" if kind == "warehouses" else "")
            values = (code, name, details.strip() or None) + ((capacity,) if kind == "warehouses" else ())
            if record_id:
                cursor.execute(f"UPDATE {table} SET ({columns}) = ({','.join(['%s'] * len(values))}), updated_at=NOW() WHERE id=%s RETURNING id", (*values, record_id))
            else:
                cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({','.join(['%s'] * len(values))}) RETURNING id", values)
            row = cursor.fetchone()
            if not row: raise ValidationError("El registro no existe.")
            cursor.execute("INSERT INTO audit_log (user_id, action, entity, entity_id) VALUES (%s,%s,%s,%s)", (actor, "MODIFICAR" if record_id else "CREAR", table, row[0]))
            return row[0]


def toggle_catalog(actor, kind, record_id, active):
    table, _, _, association = CATALOGS[kind]
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor, ("Administrador",))
            if not active:
                cursor.execute(association, (record_id,))
                if cursor.fetchone()[0]: raise ValidationError("No se puede desactivar un registro con productos o existencias activas.")
            cursor.execute(f"UPDATE {table} SET active=%s,updated_at=NOW() WHERE id=%s RETURNING id", (active, record_id))
            if not cursor.fetchone(): raise ValidationError("El registro no existe.")
            cursor.execute("INSERT INTO audit_log (user_id,action,entity,entity_id) VALUES (%s,%s,%s,%s)", (actor,"ACTIVAR" if active else "DESACTIVAR",table,record_id))
