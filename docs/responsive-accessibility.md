# Revisión responsive y de accesibilidad

Esta revisión cubre la aplicación Gradio oficial: login, navegación, detalles,
modales, formularios, tablas, estados, dashboards, reportes, configuración y
ayuda.

La referencia visual está disponible en **Administrador → Sistema UI →
Responsive y accesibilidad**.

## Breakpoints

| Contexto | Rango | Comportamiento |
| --- | --- | --- |
| Escritorio grande | 1440 px o más | Dashboards de 2–3 columnas, mayor aire lateral y preview centrado |
| Laptop | 981–1439 px | Sidebar completa, filtros en línea y tablas desplazables |
| Tablet | 701–980 px | Paneles apilados, controles de 44 px y formularios verticales |
| Móvil | 320–700 px | Navegación inferior, una columna y acciones a ancho completo |

## Pantallas revisadas

| Área | Escritorio/laptop | Tablet/móvil |
| --- | --- | --- |
| Login | Composición 60/40 | Visual superior y formulario inferior |
| Navegación | Sidebar y rail | Barra inferior desplazable |
| Detalles | Grids y timelines horizontales | Paneles y timelines verticales |
| Modales | Ancho máximo y contenido desplazable | Ancho disponible y acciones apiladas |
| Formularios | Campos en filas y tres pasos | Campos, partidas y acciones apilados |
| Tablas | Encabezado fijo y densidades | Tarjetas, selector por SKU y paginación táctil |
| Estados | Icono, mensaje y acciones en línea | Acciones a ancho completo |
| Dashboards | Módulos comparativos | Una columna y gráficas fluidas |
| Reportes | Hoja de preview y filtros en línea | Filtros apilados y preview desplazable |
| Configuración | Paneles divididos | Matrices desplazables y paneles apilados |
| Ayuda | Tour lateral y grids | Tour vertical y tooltips adaptados |

## Contraste

Los colores de texto semántico sobre blanco cumplen contraste AA:

- Acción: 4.94:1.
- Éxito: 5.34:1.
- Advertencia: 5.92:1.
- Peligro: 5.04:1.
- Información: 6.32:1.
- Texto secundario: 5.40:1.
- Texto terciario: 4.68:1.

Los fondos sutiles no se usan como único indicador. Cada estado combina texto,
badge, icono o descripción.

## Tipografía

- Metadatos: mínimo 12 px.
- Etiquetas y controles: 13–15 px.
- Texto de interfaz: 16–17 px.
- Encabezados: 18 px o más.
- La raíz conserva `font-size: 100%` para respetar preferencias del navegador.

## Teclado y foco

- Skip links en login y en cada shell por rol.
- Foco visible global mediante `--ds-focus-ring`.
- Tooltips disponibles con foco además de hover.
- Controles nativos de Gradio mantienen orden de tabulación.
- Modales, tabs, accordions, radios y formularios conservan controles
  explícitos.
- La referencia de atajos no instala listeners globales todavía.

## Campos y lectores de pantalla

- Los campos usan `label`; los obligatorios incluyen `*`.
- Ayuda contextual y validación se sitúan junto al control.
- Estados dinámicos usan `role="status"` o `role="alert"`.
- SVG informativos incluyen `aria-label`; los decorativos usan
  `aria-hidden`.
- Los destinos de skip link son enfocables con `tabindex="-1"`.
- Tablas mantienen encabezados y texto, además de color.

## Áreas táctiles

`--ds-control-height-md` es 44 px y `--ds-control-height-lg` es 48 px. En
tablet y móvil, botones, enlaces de acción, inputs, selectores y labels
interactivos reciben un mínimo de 44 px.

## Movimiento

`prefers-reduced-motion: reduce` elimina animaciones, transiciones y scroll
suave. El spinner permanece como estado estático acompañado por texto.

## Validación automatizada

Las pruebas verifican:

- Tamaño mínimo de tokens tipográficos.
- Altura de controles principales.
- Contraste AA de colores semánticos.
- Presencia de skip links.
- Foco visible.
- Reducción de movimiento.
- Breakpoints de escritorio grande, laptop, tablet y móvil.

La validación de importación/runtime de Gradio depende de que el paquete esté
disponible en el entorno de ejecución.
