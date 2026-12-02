# Centro de reportes

El centro de reportes se implementa en `inventory_ui/reports.py` y se muestra
en la navegación administrativa. Toda la generación permanece como maqueta
frontend.

## Crear reporte

El flujo incluye:

1. Selector visual del tipo de reporte.
2. Descripción del reporte seleccionado.
3. Filtros avanzados.
4. Resumen de parámetros.
5. Estado de generación.
6. Vista previa imprimible.
7. Tabla de resultados.

Los tipos disponibles son valuación, kardex, rotación y operación de
almacenes.

## Filtros avanzados

- Periodo.
- Uno o varios almacenes.
- Una o varias categorías.
- Tipos de movimiento.
- Estado de inventario.
- Agrupación.

El resumen de parámetros conserva contexto antes de generar o exportar.

## Estado de generación

La acción de generación muestra primero el estado **Cargando** y luego
**Operación exitosa**. La vista previa, tabla y resumen se actualizan en la
misma secuencia frontend.

## Vista previa y gráficas

La hoja incluye:

- Identidad del sistema y fecha.
- Cuatro indicadores.
- Gráfica de tendencia.
- Tabla resumida.
- Filtros y paginación de impresión.

El contenedor tiene ancho de hoja independiente del panel y desplazamiento
horizontal cuando el viewport es menor.

## Historial

La segunda pestaña contiene métricas del mes, reportes programados, reportes
compartidos y una tabla con folio, tipo, fecha, usuario, formato y estado.
También presenta acciones para revisar parámetros, duplicar o descargar.

## Exportación

La pantalla de exportación permite seleccionar:

- PDF, XLSX o CSV.
- Secciones incluidas.
- Orientación.
- Tamaño de página.
- Nombre de archivo.
- Identidad y fecha de generación.

El archivo CSV de demostración se encuentra en `static/report-demo.csv`.

## Diseño imprimible

La regla `@media print` oculta navegación y controles, muestra únicamente
`.report-print-sheet`, elimina sombras y bordes, ajusta márgenes y evita cortes
dentro de la tabla.

## Responsive

En tablet, tipos de reporte se organizan en dos columnas y filtros/exportación
se apilan. En móvil, selectores, parámetros, historial y acciones usan una sola
columna; la hoja de preview conserva desplazamiento para no deformar la tabla.
