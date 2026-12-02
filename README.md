# Sistema de inventarios

Dashboard multi-almacén desarrollado con Python, Gradio y PostgreSQL.

## Interfaz principal

La aplicación y todas sus pantallas se definen en `app.py` mediante componentes
de Gradio. Los estilos claros del dashboard están en `static/styles.css`.

La carpeta `src/` conserva únicamente la maqueta visual utilizada durante la
exploración inicial y no forma parte de la aplicación Python ni del despliegue
final.

## Arquitectura del frontend

La interfaz Gradio está dividida por responsabilidad:

```text
app.py                         # Punto de entrada
inventory_ui/
├── application.py             # Composición y eventos de navegación
├── auth.py                    # Login y cierre de sesión demostrativos
├── components.py              # Componentes y páginas compartidas
├── config.py                  # Menús disponibles por rol
├── data.py                    # Fixtures visuales que aún no son operativos
├── feedback.py                # Estados vacío, carga, error y acceso denegado
└── views/
    ├── admin.py               # Vistas del administrador
    ├── worker.py              # Vistas del trabajador
    └── client.py              # Vistas del cliente
static/
├── tokens.css                 # Tokens semánticos del sistema de diseño
└── styles.css                 # Componentes visuales y responsive
docs/
├── design-system.md           # Reglas de uso del sistema visual
└── navigation.md              # Patrón de navegación global
```

La autenticación, la tabla administrada de inventario y el alta de productos
consumen PostgreSQL mediante `database.py` e `inventory_service.py`. Las
consultas usan parámetros y la capa visual no recibe credenciales.

El administrador dispone además de la pantalla **Sistema UI**, que funciona
como catálogo visual de colores, tipografía, espaciado, estados, iconos,
controles y superficies.

## Ejecución local

1. Crea un entorno virtual e instala dependencias:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Crea la base de datos y aplica el esquema y los datos iniciales:

   ```bash
   python scripts/setup_database.py
   ```
3. Copia `.env.example` a `.env` y configura `DATABASE_URL`.
4. Ejecuta:

   ```bash
   python app.py
   ```

Sin `DATABASE_URL`, la aplicación muestra un error de conexión y no sustituye
PostgreSQL con datos en memoria.

## Seguridad y transacciones

- Todas las consultas variables usan parámetros de `psycopg`.
- Las altas, modificaciones, bajas y movimientos se ejecutan dentro de una
  transacción con reversión automática ante errores.
- Los movimientos validan el rol, bloquean el producto durante el cambio y
  rechazan existencias negativas.
- Las eliminaciones de productos son lógicas para preservar el historial.
- Cada mutación genera una entrada en `audit_log`.
