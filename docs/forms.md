# Formularios operativos

Los formularios unificados viven en `inventory_ui/forms.py`. Los flujos
completos se utilizan en todas las páginas de movimientos y en la creación de
solicitudes del cliente.

La implementación es una maqueta frontend: validaciones, borradores,
confirmaciones y cambios de paso no persisten información.

## Anatomía de campo

- La etiqueta termina en `*` cuando el dato es obligatorio.
- La ayuda contextual explica formato, procedencia o consecuencia.
- La validación aparece inmediatamente debajo del campo relacionado.
- Los textos limitados muestran contador y cambian a advertencia al acercarse
  al máximo.
- Los valores derivados de la sesión se muestran deshabilitados.
- Los catálogos extensos permiten escribir para filtrar o capturar un valor.
- Las fechas utilizan un selector dedicado.

Los mensajes de validación siempre incluyen texto y no dependen solo del color.

## Flujo de múltiples pasos

Ambos formularios usan tres etapas:

1. **Datos:** contexto, fecha, almacén o ruta y campos administrativos.
2. **Partidas o productos:** selector con autocompletado, cantidad y tabla.
3. **Revisión:** resumen de cabecera, totales, partidas y notas.

El stepper diferencia pasos completados, activos y pendientes. Volver conserva
el contenido de los controles. La validación bloquea el avance cuando faltan
datos obligatorios o no existen partidas.

## Formulario de movimiento

Incluye:

- Tipo de movimiento y folio.
- Fecha, responsable deshabilitado, origen y destino.
- Validación de rutas para transferencias.
- Múltiples productos con disponibilidad.
- Notas con contador.
- Resumen de tipo, folio, fecha, ruta, partidas y unidades.
- Guardado como borrador en cada etapa.
- Confirmación final explícita.

Las páginas de entrada, salida y transferencia reutilizan el mismo componente
con valores iniciales adecuados a cada operación.

## Formulario de solicitud

Incluye:

- Solicitante deshabilitado.
- Almacén, fecha requerida, centro de costo con autocompletado y prioridad.
- Múltiples productos y cantidades.
- Instrucciones para almacén con contador.
- Resumen de fecha, ubicación, productos y unidades.
- Guardado como borrador en cada etapa.
- Confirmación antes de enviar.

## Partidas

La tabla muestra producto, cantidad, unidad y disponibilidad. Agregar valida:

- Producto seleccionado.
- Cantidad mayor que cero.
- Producto no duplicado.

La acción de eliminación retira la última partida de forma predecible en esta
maqueta. Una implementación conectada podrá sustituirla por selección de
renglón sin cambiar la estructura visual.

## Responsive

En escritorio, los campos comparten filas y el resumen utiliza cuatro métricas.
En móvil, campos, métricas y acciones se apilan; la tabla conserva
desplazamiento horizontal y la acción primaria permanece al final.
