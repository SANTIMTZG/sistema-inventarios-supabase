# Sistema de inventarios

Dashboard multi-almacén desarrollado con Python, Gradio, React, FastAPI y PostgreSQL.

## Interfaz principal

Gradio es la única interfaz pública, en `/`. El componente personalizado
`gr.HTML` de `inventory_ui/unified.py` monta el diseño original de Figma,
compilado desde `src/App.tsx` y `src/index.css`, en un DOM aislado para conservar
los estilos. Los indicadores del resumen se consultan mediante un callback
Python de Gradio; las demás operaciones usan la API JSON con la misma sesión.
La ruta anterior `/gradio/` redirige al dashboard unificado.

## Arquitectura del frontend

La interfaz y el backend están divididos por responsabilidad:

```text
app.py                         # Punto de entrada FastAPI + Gradio
inventory_ui/unified.py        # Componente HTML y callback de resumen de Gradio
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

`app.py` publica los archivos del diseño en `/figma-assets` y monta la
aplicación Gradio en `/`.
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
