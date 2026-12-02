# Ayuda y experiencia inicial

La página `Ayuda` está disponible en la navegación de Administrador,
Trabajador y Cliente. La implementación vive en `inventory_ui/help.py`.

## Recorrido inicial

Cada rol recibe cuatro pasos específicos:

- Administrador: resumen, inventario, operaciones y reportes.
- Trabajador: jornada, operaciones, existencias e incidencias.
- Cliente: resumen, productos, solicitudes y seguimiento.

El usuario puede avanzar, retroceder o reiniciar. El progreso muestra pasos
completados, activo y pendientes.

## Ayuda contextual

Las tarjetas explican búsqueda global, acciones críticas y trazabilidad. Este
patrón mantiene la ayuda cerca de la tarea sin convertirla en un bloqueo.

## Tooltips

Los ejemplos se abren mediante hover o foco de teclado. Utilizan
`data-tooltip`, texto accesible y posicionamiento adaptable. Los tooltips se
reservan para explicaciones breves; contenido largo pertenece al centro de
ayuda.

## Glosario de estados

Incluye Disponible, En proceso, Pendiente, Crítico e Inactivo. Cada entrada
combina badge, nombre y explicación operativa.

## Preguntas frecuentes

Las preguntas cubren permisos de edición, borradores, reversión de movimientos,
filtros, descargas y sesiones activas. Se presentan como accordions para
facilitar lectura y exploración.

## Atajos de teclado

La especificación visual agrupa navegación, formularios y tablas. Incluye
búsqueda, rutas rápidas, guardado, pasos, cierre de modales, selección,
paginación y exportación.

Los atajos todavía no instalan listeners globales; permanecen documentados como
comportamiento frontend futuro.

## Acerca del sistema

La pantalla identifica:

- Nombre y propósito.
- Tecnología de interfaz.
- Rol actual.
- Sistema de diseño.
- Entorno de demostración.

## Contacto y soporte

El formulario solicita tema, prioridad, descripción y adjuntos. Valida que
exista una descripción y muestra confirmación local; no envía datos. También
documenta canal, horario y tiempos objetivo.

## Responsive y accesibilidad

- Tour y paneles se apilan en móvil.
- Tooltips funcionan con hover y foco.
- Los atajos usan elementos `kbd`.
- FAQ utiliza controles nativos de Gradio.
- Acciones móviles ocupan todo el ancho.
- Los estados y progresos incluyen texto además de color.
