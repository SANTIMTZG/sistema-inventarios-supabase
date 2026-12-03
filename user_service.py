"""Administrative user management without exposing password hashes."""

import re
import bcrypt

from database import transaction
from inventory_service import ValidationError, _require_role


def list_users(actor_id: int):
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute("""SELECT u.id, u.full_name, u.email, r.name, w.name, u.active, u.last_login_at
                              FROM app_user u JOIN role r ON r.id = u.role_id
                              LEFT JOIN warehouse w ON w.id = u.warehouse_id
                              ORDER BY u.full_name, u.id""")
            return cursor.fetchall()


def create_user(actor_id: int, name: str, email: str, role: str, warehouse: str | None, password: str):
    name, email = name.strip(), email.strip().lower()
    if not name or len(name) > 160 or len(email) > 180 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValidationError("Ingresa un nombre y correo válidos.")
    if len(password) < 12 or len(password.encode("utf-8")) > 72:
        raise ValidationError("La contraseña debe tener al menos 12 caracteres y máximo 72 bytes.")
    if role not in ("Administrador", "Trabajador", "Cliente"):
        raise ValidationError("Selecciona un rol válido.")
    with transaction() as connection:
        with connection.cursor() as cursor:
            _require_role(cursor, actor_id, ("Administrador",))
            cursor.execute("SELECT id FROM role WHERE name = %s", (role,))
            role_row = cursor.fetchone()
            if not role_row:
                raise ValidationError("El rol no existe.")
            warehouse_id = None
            if role == "Trabajador":
                cursor.execute("SELECT id FROM warehouse WHERE name = %s AND active", (warehouse,))
                warehouse_row = cursor.fetchone()
                if not warehouse_row:
                    raise ValidationError("Selecciona un almacén activo.")
                warehouse_id = warehouse_row[0]
            cursor.execute("SELECT id FROM app_user WHERE lower(email) = %s", (email,))
            if cursor.fetchone():
                raise ValidationError("Ya existe una cuenta con ese correo.")
            password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            cursor.execute("""INSERT INTO app_user (role_id, warehouse_id, full_name, email, password_hash)
                              VALUES (%s, %s, %s, %s, %s) RETURNING id""", (role_row[0], warehouse_id, name, email, password_hash))
            user_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO audit_log (user_id, action, entity, entity_id) VALUES (%s, 'CREAR', 'app_user', %s)", (actor_id, user_id))
            return user_id


def change_password(actor_id: int, current: str, replacement: str):
    if len(replacement) < 12 or len(replacement.encode("utf-8")) > 72 or len(current.encode("utf-8")) > 72:
        raise ValidationError("La nueva contraseña requiere entre 12 caracteres y 72 bytes.")
    with transaction() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT password_hash FROM app_user WHERE id = %s AND active FOR UPDATE", (actor_id,))
            row = cursor.fetchone()
            if not row or not bcrypt.checkpw(current.encode("utf-8"), row[0].encode("utf-8")):
                raise ValidationError("La contraseña actual es incorrecta.")
            digest = bcrypt.hashpw(replacement.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            cursor.execute("UPDATE app_user SET password_hash = %s, updated_at = NOW() WHERE id = %s", (digest, actor_id))
            cursor.execute("INSERT INTO audit_log (user_id, action, entity, entity_id) VALUES (%s, 'CAMBIAR_CONTRASENA', 'app_user', %s)", (actor_id, actor_id))
