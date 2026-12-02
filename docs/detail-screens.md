# Pantallas de detalle

Las pantallas profundas viven en `inventory_ui/views/details.py` y se conectan
desde `inventory_ui/application.py`. Son interfaces de demostración: todos los
datos, formularios, archivos y mensajes de confirmación permanecen en el
frontend y no escriben en servicios externos.

## Rutas ocultas

`inventory_ui/config.py` separa las páginas visibles de navegación de las rutas
de detalle. Las rutas ocultas participan en la visibilidad del contenido, pero
no aparecen como opciones del sidebar ni de la navegación móvil.

- Administrador: producto, edición de producto, movimiento y usuario.
- Trabajador: producto, movimiento e incidencia.
- Cliente: producto y solicitud.

Al abrir un registro, `deep_navigation_updates()` conserva seleccionada la
página padre y actualiza de forma atómica sidebar, navegación móvil, grupo
visible y breadcrumbs. Los botones para volver restauran la página de origen.
En los movimientos del trabajador, un estado local recuerda si el acceso se
realizó desde entradas, salidas o transferencias.

## Producto

- Ficha completa y estado de inventario.
- Existencias por almacén y alerta de mínimo.
- Kardex visual de 30 días.
- Proveedores relacionados y movimientos recientes.
- Formulario de edición disponible para administración.

## Movimiento

- Partidas, cantidades, costos y total.
- Origen, destino y persona responsable.
- Línea de tiempo y estado de la transacción.
- Flujo visual para cancelación o reversión con motivo y auditoría.

## Solicitud

- Partidas solicitadas y preparadas.
- Etapas de solicitud, aprobación, preparación y entrega.
- Comentarios y carga de evidencia.
- Vista de cancelación con justificación.

## Incidencia

- Prioridad, responsable y diferencias detectadas.
- Seguimiento cronológico.
- Carga de evidencias.
- Resolución y cierre.

## Usuario

- Perfil administrativo, rol y almacenes asignados.
- Matriz de permisos.
- Actividad reciente.
- Edición de cuenta y acción de suspensión.

## Comportamiento adaptable

Los paneles se apilan en anchos intermedios. En móvil, los encabezados de
detalle, rutas, líneas de tiempo, etapas, alertas y definiciones cambian a una
composición vertical que mantiene legibles las acciones y los estados.
