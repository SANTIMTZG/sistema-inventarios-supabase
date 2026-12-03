# Sistema de inventarios

Dashboard multi-almacén desarrollado con Python, Gradio, React, FastAPI y PostgreSQL.

## Interfaz principal

La página principal utiliza directamente la maqueta original de `src/App.tsx`
y `src/index.css`. FastAPI sirve el build generado por Vite y expone la API
JSON. La interfaz académica de Gradio está disponible en `/gradio/`: comparte
la sesión autenticada, el backend PostgreSQL y los tokens de diseño de Figma.
Desde el menú de cualquier usuario autenticado, elige **Interfaz Gradio**.
Incluye un dashboard con datos reales, filtros de inventario y un formulario de
creación, modificación y eliminación lógica reservado al administrador.
No es una maqueta ni utiliza los datos estáticos de las pantallas anteriores.

## Arquitectura del frontend

La interfaz y el backend están divididos por responsabilidad:

```text
app.py                         # Punto de entrada FastAPI + React
inventory_api.py               # API, sesiones y permisos por rol
inventory_service.py           # Transacciones de inventario
report_service.py              # Consultas y reportes parametrizados
src/
├── App.tsx                    # Pantallas originales de Figma Make
├── api.ts                     # Cliente same-origin sin credenciales
└── index.css                  # Diseño, animaciones y responsive
```

La autenticación, inventario, movimientos, solicitudes e indicadores consumen
PostgreSQL mediante consultas parametrizadas. El navegador solo recibe datos
JSON autorizados para la sesión y nunca recibe `DATABASE_URL`.

## Ejecución local

1. Crea un entorno virtual e instala dependencias:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   corepack enable
   pnpm install
   pnpm build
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

## Despliegue en Render

El archivo `render.yaml` define el servicio web de producción. Render instala
FastAPI, Uvicorn, Gradio y psycopg, compila React, prepara el esquema de PostgreSQL y
arranca la aplicación ASGI con el puerto asignado mediante `PORT`.

1. Crea un Blueprint desde este repositorio y usa la rama `main`.
2. Configura `DATABASE_URL` como variable secreta en el panel de Render. No
   guardes la URL ni las credenciales en Git.
3. Despliega el servicio. Render ejecutará la preparación de la base de datos y
   después `uvicorn app:app --host 0.0.0.0 --port $PORT`.
4. Comprueba `/healthz`; debe responder `{"status":"ok"}`.

`app.py` monta Gradio antes de servir el build de `src/App.tsx` y
`src/index.css` con `StaticFiles`.
Las rutas `/api/*` conservan autenticación, roles y transacciones del backend.
`DATABASE_URL` y `SESSION_SECRET` solo existen en Render y nunca se incorporan
al bundle del navegador.

## Seguridad y transacciones

- Todas las consultas variables usan parámetros de `psycopg`.
- Las altas, modificaciones, bajas y movimientos se ejecutan dentro de una
  transacción con reversión automática ante errores.
- Los movimientos validan el rol, bloquean el producto durante el cambio y
  rechazan existencias negativas.
- Las eliminaciones de productos son lógicas para preservar el historial.
- Cada mutación genera una entrada en `audit_log`.
