"""Configuración de navegación por rol."""

ADMIN_PAGES = [
    "Resumen",
    "Inventario",
    "Movimientos",
    "Catálogos",
    "Transacciones",
    "Reportes",
    "Usuarios",
    "Auditoría",
    "Sistema UI",
    "Ayuda",
    "Configuración",
]

WORKER_PAGES = [
    "Mi jornada",
    "Entradas",
    "Salidas",
    "Transferencias",
    "Existencias",
    "Incidencias",
    "Ayuda",
    "Configuración",
]

CLIENT_PAGES = [
    "Mi resumen",
    "Productos",
    "Solicitudes",
    "Historial",
    "Mi perfil",
    "Ayuda",
    "Configuración",
]

ADMIN_DETAIL_ROUTES = [
    "Detalle producto",
    "Editar producto",
    "Detalle movimiento",
    "Detalle usuario",
]
WORKER_DETAIL_ROUTES = [
    "Detalle producto",
    "Detalle movimiento",
    "Detalle incidencia",
]
CLIENT_DETAIL_ROUTES = [
    "Detalle producto",
    "Detalle solicitud",
]

ADMIN_ROUTES = [*ADMIN_PAGES, *ADMIN_DETAIL_ROUTES]
WORKER_ROUTES = [*WORKER_PAGES, *WORKER_DETAIL_ROUTES]
CLIENT_ROUTES = [*CLIENT_PAGES, *CLIENT_DETAIL_ROUTES]
