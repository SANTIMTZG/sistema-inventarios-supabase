# Dashboards por rol

Los módulos visuales se definen en `inventory_ui/dashboards.py` y se insertan
desde las vistas de administrador, trabajador y cliente. Todos los datos son
fixtures frontend.

## Administrador

El dashboard prioriza supervisión y decisiones:

- Comparación entre almacenes mediante existencia, ocupación y movimientos.
- Distribución del valor por categoría.
- Tendencia de valuación de seis meses.
- Productos con mayor rotación.
- Actividad reciente de usuarios.
- Alertas ordenadas por severidad.
- Resumen conjunto de solicitudes e incidencias.

Las visualizaciones incluyen etiquetas, valores y leyendas; ninguna depende
únicamente del color.

## Trabajador

El inicio operativo prioriza el turno actual:

- Bandeja de tareas con acción y hora objetivo.
- Prioridades del turno.
- Operaciones pendientes por tipo.
- Transferencias por recibir.
- Incidencias asignadas.
- Progreso de jornada y tiempo restante.

Las tareas completadas conservan contexto visual y las pendientes mantienen
acciones concretas.

## Cliente

El portal se centra en disponibilidad y seguimiento:

- Estado y etapas de la solicitud activa.
- Productos frecuentes con acceso rápido.
- Favoritos y alertas de disponibilidad.
- Disponibilidad agregada por almacén.
- Entregas próximas.
- Historial resumido de solicitudes.

## Composición

Cada dashboard conserva las métricas principales del rol y añade módulos en
filas de dos o tres columnas. Los paneles usan los tokens, badges e iconos del
sistema de diseño.

## Responsive

- Escritorio: módulos comparativos en dos o tres columnas.
- Tablet: paneles apilados para conservar legibilidad.
- Móvil: héroes, progresos, tareas y etapas cambian a una composición vertical.
- Las gráficas SVG mantienen proporción y texto legible.
- Las acciones ocupan el ancho disponible cuando es necesario.
