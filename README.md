# Sistema de inventarios

Dashboard multi-almacén desarrollado con Python, Gradio y PostgreSQL.

## Ejecución local

1. Crea un entorno virtual e instala dependencias:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Crea la base de datos y aplica `database/schema.sql`.
3. Copia `.env.example` a `.env` y configura `DATABASE_URL`.
4. Ejecuta:

   ```bash
   python app.py
   ```

Sin `DATABASE_URL`, la aplicación habilita los tres usuarios de demostración
mostrados en la pantalla de acceso.
