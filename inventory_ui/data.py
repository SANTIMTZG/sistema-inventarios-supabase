"""Datos demostrativos usados durante la fase de frontend."""

DEMO_USERS = {
    "admin@almacen.com": ("Admin123!", "Administrador"),
    "operador@almacen.com": ("Operador123!", "Trabajador"),
    "cliente@almacen.com": ("Cliente123!", "Cliente"),
}

PRODUCTS = [
    ["FER-2048", "Taladro modelo X2", "Herramientas", "Central", 4, "$2,480", "Crítico"],
    ["SEG-1140", "Guantes de carnaza", "Seguridad", "Norte", 12, "$185", "Bajo"],
    ["PIN-0093", "Pintura blanca 19 L", "Materiales", "Sur", 7, "$1,240", "Bajo"],
    ["ELE-0328", "Cable THW calibre 12", "Eléctrico", "Central", 184, "$22", "Disponible"],
    ["HER-1082", "Juego de llaves 12 pzas.", "Herramientas", "Norte", 68, "$890", "Disponible"],
    ["SEG-0451", "Casco industrial blanco", "Seguridad", "Sur", 92, "$340", "Disponible"],
]

MOVEMENTS = [
    ["ENTRADA", "OC-10928", "Compra a proveedor", "Central", "+240", "Lucía Herrera", "12 nov · 10:42"],
    ["SALIDA", "SAL-03841", "Salida a producción", "Norte", "-84", "Diego Santos", "12 nov · 10:18"],
    ["TRANSFERENCIA", "TR-00219", "Central → Sur", "Sur", "+36", "Carlos Méndez", "12 nov · 09:56"],
    ["AJUSTE", "AJ-00842", "Conteo físico", "Central", "-12", "Diego Santos", "12 nov · 08:32"],
]

USERS = [
    ["Lucía Herrera", "admin@almacen.com", "Administrador", "Todos", "Activo", "Hoy, 10:42"],
    ["Diego Santos", "operador@almacen.com", "Trabajador", "Central", "Activo", "Hoy, 10:18"],
    ["Ana Torres", "ana@almacen.com", "Trabajador", "Norte", "Activo", "11 nov, 16:20"],
    ["Sofía Moreno", "cliente@almacen.com", "Cliente", "Externo", "Activo", "Hoy, 10:32"],
]

REQUESTS = [
    ["#P-1092", "12 nov 2025", "12 artículos", "Central", "En preparación", "72%"],
    ["#P-1084", "8 nov 2025", "8 artículos", "Central", "Entregado", "100%"],
    ["#P-1069", "28 oct 2025", "5 artículos", "Norte", "Entregado", "100%"],
]
