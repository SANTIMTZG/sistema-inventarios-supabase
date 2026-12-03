from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class ProductionMountTests(TestCase):
    def test_fastapi_mounts_gradio_with_render_port(self):
        source = (ROOT / "app.py").read_text(encoding="utf-8")
        for symbol in (
            "FastAPI(",
            "gr.mount_gradio_app(",
            "css=DESIGN_SYSTEM_CSS",
            "theme=DESIGN_SYSTEM_THEME",
            'os.getenv("PORT", "7860")',
            "uvicorn.run(",
        ):
            self.assertIn(symbol, source)

        mount = source.split("gr.mount_gradio_app(", 1)[1]
        self.assertIn("css=DESIGN_SYSTEM_CSS", mount)
        self.assertIn("theme=DESIGN_SYSTEM_THEME", mount)

    def test_design_system_css_is_loaded_from_existing_files(self):
        source = (
            ROOT / "inventory_ui" / "application.py"
        ).read_text(encoding="utf-8")
        self.assertIn('"static" / "styles.css"', source)
        self.assertIn('"static" / "tokens.css"', source)
        self.assertIn("DESIGN_SYSTEM_CSS", source)
        self.assertIn("DESIGN_SYSTEM_THEME", source)
        self.assertIn("css=css", source)
        self.assertIn("theme=theme", source)

    def test_render_blueprint_uses_python_and_preserves_database_url(self):
        blueprint = (ROOT / "render.yaml").read_text(encoding="utf-8")
        self.assertIn("runtime: python", blueprint)
        self.assertIn("uvicorn app:app", blueprint)
        self.assertIn("python scripts/setup_database.py", blueprint)
        self.assertIn("DATABASE_URL", blueprint)
        self.assertIn("sync: false", blueprint)

    def test_gradio_six_and_asgi_dependencies_are_pinned(self):
        requirements = (ROOT / "requirements.txt").read_text(
            encoding="utf-8"
        )
        self.assertIn("gradio==6.33.0", requirements)
        self.assertIn("fastapi", requirements)
        self.assertIn("uvicorn", requirements)
