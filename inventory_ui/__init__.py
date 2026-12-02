"""Frontend Gradio modular para el sistema de inventarios."""


def build_app():
    """Load Gradio only when the application is actually constructed."""
    from .application import build_app as create_application

    return create_application()


__all__ = ["build_app"]
