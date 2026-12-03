from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class ProductionMountTests(TestCase):
    def test_fastapi_mounts_the_single_gradio_dashboard(self):
        source = (ROOT / "app.py").read_text(encoding="utf-8")
        for symbol in (
            "FastAPI(",
            "SessionMiddleware",
            "app.include_router(router)",
            'os.getenv("PORT", "7860")',
            "uvicorn.run(",
        ):
            self.assertIn(symbol, source)
        self.assertIn('path="/"', source)
        self.assertIn("build_unified_app()", source)
        self.assertIn("css=UNIFIED_CSS", source)
        self.assertNotIn('app.mount("/figma-assets"', source)

    def test_gradio_owns_the_production_interface(self):
        app = (ROOT / "static" / "native_dashboard.js").read_text(encoding="utf-8")
        css = (ROOT / "static" / "dashboard_design.css").read_text(encoding="utf-8")
        self.assertIn('class="app-shell"', app)
        self.assertIn('class="login-page"', app)
        self.assertIn("@media (max-width: 720px)", css)
        self.assertIn("linear-gradient(145deg", css)
        self.assertIn('/auth/login', app)
        self.assertNotIn('ReactDOM', app)

    def test_api_preserves_database_auth_and_role_checks(self):
        source = (ROOT / "inventory_api.py").read_text(encoding="utf-8")
        self.assertIn("authenticate_user", source)
        self.assertIn('Depends(_roles("Administrador"))', source)
        self.assertIn('Depends(_roles("Administrador", "Trabajador"))', source)
        self.assertIn("register_movement(", source)
        self.assertNotIn("DATABASE_URL", (ROOT / "src" / "api.ts").read_text())

    def test_render_builds_python_and_preserves_database_url(self):
        blueprint = (ROOT / "render.yaml").read_text(encoding="utf-8")
        self.assertIn("runtime: python", blueprint)
        self.assertNotIn("pnpm build", blueprint)
        self.assertIn("uvicorn app:app", blueprint)
        self.assertIn("python scripts/setup_database.py", blueprint)
        self.assertIn("DATABASE_URL", blueprint)
        self.assertIn("SESSION_SECRET", blueprint)
        self.assertIn("generateValue: true", blueprint)

    def test_asgi_dependencies_include_gradio(self):
        requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("fastapi", requirements)
        self.assertIn("uvicorn", requirements)
        self.assertIn("itsdangerous", requirements)
        self.assertIn("bcrypt", requirements)
        self.assertIn("gradio==6.33.0", requirements)
