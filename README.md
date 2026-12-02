# Sistema de inventarios

Dashboard multi-almacén desarrollado con Python, Gradio y PostgreSQL.

## Interfaz principal

La aplicación y todas sus pantallas se definen en `app.py` mediante componentes
de Gradio. Los estilos claros del dashboard están en `static/styles.css`.

La carpeta `src/` conserva únicamente la maqueta visual utilizada durante la
exploración inicial y no forma parte de la aplicación Python ni del despliegue
final.

## Ejecución local

1. Crea un entorno virtual e instala dependencias:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Crea la base de datos y aplica el esquema y los datos iniciales:

   ```bash
   psql "$DATABASE_URL" -f database/schema.sql
   psql "$DATABASE_URL" -f database/seed.sql
   ```
3. Copia `.env.example` a `.env` y configura `DATABASE_URL`.
4. Ejecuta:

   ```bash
   python app.py
   ```

Sin `DATABASE_URL`, la aplicación habilita los tres usuarios de demostración
mostrados en la pantalla de acceso.

## Seguridad y transacciones

- Todas las consultas variables usan parámetros de `psycopg`.
- Las altas, modificaciones, bajas y movimientos se ejecutan dentro de una
  transacción con reversión automática ante errores.
- Los movimientos validan el rol, bloquean el producto durante el cambio y
  rechazan existencias negativas.
- Las eliminaciones de productos son lógicas para preservar el historial.
- Cada mutación genera una entrada en `audit_log`.
