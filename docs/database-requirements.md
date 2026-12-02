# Cumplimiento de base de datos

La entrega utiliza **Python + Gradio + PostgreSQL de Supabase** con el
controlador `psycopg`. `DATABASE_URL` se almacena como variable de entorno y
nunca se incluye en el repositorio.

## Matriz de requisitos

| Requisito | Implementación |
|---|---|
| 8 tablas relacionadas | 13 tablas en `database/schema.sql` |
| 1000 registros | Más de 2,000 registros deterministas en `database/seed.sql` |
| 20 consultas | `database/queries.sql`, Q01–Q20 |
| 3 vistas | `v_inventory_status`, `v_movement_detail`, `v_request_summary` |
| 3 roles | Administrador, Trabajador y Cliente |
| 4 procedimientos | Cambio de stock, transferencia, aprobación y cancelación |
| 3 funciones | Stock disponible, valuación y rotación |
| 3 triggers | Fechas, validación de balance y auditoría; se incluyen 5 |
| 2 transacciones | Transferencia y aprobación de solicitud |
| 2 pruebas de concurrencia | `tests/test_database_concurrency.py` |
| 2 aislamientos | READ COMMITTED, REPEATABLE READ y SERIALIZABLE |
| 3 reportes | Valuación, kardex y rotación/cobertura |
| 1 dashboard | Dashboard administrativo en Gradio |
| 4 indicadores | Valor, unidades, bajo mínimo y movimientos del día |
| 3 gráficas | Almacenes, categorías y tendencia de movimientos |

## Instalación

```bash
pip install -r requirements.txt
python scripts/setup_database.py
python app.py
```

El instalador aplica primero el esquema idempotente y carga el seed cuando la
tabla de productos está vacía.

## Seguridad

- Todas las entradas variables se envían mediante parámetros `%s`.
- Las contraseñas se almacenan con `pgcrypto` y `crypt`.
- La autorización se valida contra el rol activo antes de cada mutación.
- Los productos se eliminan de forma lógica.
- Las operaciones relevantes escriben en `audit_log`.
- La interfaz devuelve estados diferenciados para validación, autorización,
  conectividad y errores generales.

## Transacciones y concurrencia

`register_movement()` usa transacciones y bloqueos dentro de
`register_stock_change()`. `transfer_inventory()` utiliza `SERIALIZABLE` y
`approve_material_request()` utiliza `REPEATABLE READ` con `FOR UPDATE`.

Las pruebas de integración no se ejecutan contra una base compartida por
defecto. Para una base de pruebas:

```bash
RUN_DATABASE_TESTS=1 python -m unittest tests.test_database_concurrency -v
```

`database/concurrency.sql` contiene además los pasos para demostrar dos
sesiones manuales durante la exposición.
