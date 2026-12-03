"""Single Gradio screen using the Figma design as a custom HTML component."""

from html.parser import HTMLParser
from pathlib import Path
import json

import gradio as gr
from fastapi import HTTPException

from inventory_api import _user, dashboard, products, requests as material_requests


class _Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.script = None
        self.styles = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "script" and attrs.get("type") == "module" and attrs.get("src", "").startswith("/assets/"):
            self.script = attrs["src"].replace("/assets/", "/figma-assets/", 1)
        if tag == "link" and attrs.get("rel") == "stylesheet" and attrs.get("href", "").startswith("/assets/"):
            self.styles.append(attrs["href"].replace("/assets/", "/figma-assets/", 1))


def load_summary(kind: str, request: gr.Request):
    """Gradio callback; the signed FastAPI session determines the user's role."""
    raw_request = getattr(request, "request", request)
    user = _user(raw_request)
    if kind == "dashboard" and user["role"] in ("Administrador", "Trabajador"):
        return dashboard(user)
    if kind == "requests" and user["role"] == "Cliente":
        return material_requests(user)
    raise HTTPException(status_code=403, detail="No tienes permiso para consultar este resumen.")


def search_products(query: str, request: gr.Request):
    """Connect the custom search and inventory list to the same Python service."""
    user = _user(getattr(request, "request", request))
    return products(search=str(query or "")[:160], warehouse_id=None, user=user)


UNIFIED_CSS = """
body, .gradio-container { margin: 0 !important; background: #f3f2ed !important; }
.gradio-container { max-width: none !important; width: 100% !important; min-height: 100vh; padding: 0 !important; }
.gradio-container .main, .gradio-container .wrap, .gradio-container .contain { max-width: none !important; padding: 0 !important; gap: 0 !important; }
#unified-dashboard, #unified-dashboard > div { border: 0 !important; padding: 0 !important; margin: 0 !important; background: transparent !important; width: 100% !important; }
#unified-dashboard .figma-host { display: block; width: 100%; min-height: 100vh; }
.gradio-container > footer { display: none !important; }
"""


def build_unified_app(dist_dir: Path):
    assets = _Assets()
    entry = dist_dir / "index.html"
    if entry.is_file():
        assets.feed(entry.read_text(encoding="utf-8"))
    with gr.Blocks(title="Almacén · Control de inventario", fill_width=True, fill_height=True, analytics_enabled=False) as app:
        if not assets.script:
            gr.Markdown("El diseño no está compilado. Ejecuta `pnpm build` antes de iniciar.")
        else:
            gr.HTML(
                html_template='<div class="figma-host" aria-label="Sistema de inventarios"><span>Cargando Almacén…</span></div>',
                elem_id="unified-dashboard",
                container=False,
                padding=False,
                apply_default_css=False,
                server_functions=[load_summary, search_products],
                js_on_load=f"""
                    const host = element.querySelector('.figma-host');
                    import({json.dumps(assets.script)}).then(() => {{
                      window.mountInventoryDashboard(host, {json.dumps(assets.styles)}, (kind, query) => kind === 'products' ? server.search_products(query || '') : server.load_summary(kind));
                    }}).catch(() => {{ host.textContent = 'No fue posible cargar Almacén. Recarga la página.'; }});
                """,
            )
    return app
