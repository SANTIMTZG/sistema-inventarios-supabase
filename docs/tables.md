# Tablas administradas

El patrón canónico se implementa en `inventory_ui/tables.py` y se utiliza en
Inventario para administradores, trabajadores y clientes. Los datos continúan
siendo fixtures frontend.

## Barra principal

Incluye búsqueda, filtros principales, limpieza de filtros y exportación CSV.
Los filtros aplicados se representan como chips con etiquetas explícitas. Si
no existen coincidencias, la tabla se sustituye por el estado unificado
**Sin resultados**.

## Ordenamiento

El selector de orden indica columna y dirección:

- SKU ascendente o descendente.
- Producto ascendente o descendente.
- Existencia de menor a mayor o de mayor a menor.

Cambiar el orden restablece la paginación a la primera página.

## Paginación

El usuario puede elegir 3, 5 o 10 filas por página. El pie informa:

- Intervalo visible.
- Total de registros filtrados.
- Página actual y total de páginas.

Anterior y Siguiente se deshabilitan automáticamente en los límites.

## Selección y acciones

Seleccionar una celda alterna la selección de toda su fila mediante el SKU. La
barra masiva aparece solo cuando existe al menos una fila seleccionada y
ofrece:

- Cambiar estado.
- Asignar categoría.
- Exportar selección.
- Limpiar selección.

El menú por registro incluye ver detalle, editar, duplicar y desactivar. Las
acciones muestran confirmación frontend y no modifican datos persistentes.

## Columnas y densidad

El configurador permite ocultar o mostrar columnas. Si se desmarcan todas, se
mantienen SKU y Producto como columnas mínimas para preservar contexto.

La densidad cómoda prioriza lectura; la compacta reduce el espacio vertical
para operaciones de alta densidad.

## Encabezados fijos

Los encabezados permanecen visibles dentro del área desplazable. Cada columna
muestra un indicador de orden disponible; la dirección activa se expresa
también en el selector para no depender solo del icono.

## Exportación

El botón descarga `static/inventory-demo.csv`, una representación estática de
los datos de demostración. La exportación conectada podrá respetar filtros,
columnas y selección sin cambiar el patrón visual.

## Responsive móvil

En pantallas pequeñas:

- Los controles se apilan.
- La tabla se transforma visualmente en tarjetas resumidas.
- Un selector móvil conserva la selección funcional por SKU.
- Acciones masivas y menús ocupan todo el ancho.
- La paginación mantiene botones táctiles y contador centrado.
