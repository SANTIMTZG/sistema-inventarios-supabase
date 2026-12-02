# Sistema de diseño del inventario

Este documento es la fuente de verdad para las interfaces Gradio. Los valores
se definen en `static/tokens.css`, las primitivas HTML en
`inventory_ui/design_system.py` y la referencia visual en la pantalla
administrativa **Sistema UI**.

## Principios

1. **Claridad operativa:** los datos y acciones críticas tienen prioridad.
2. **Semántica antes que apariencia:** éxito, advertencia y peligro no se usan
   como decoración.
3. **Densidad controlada:** tablas compactas y formularios cómodos.
4. **Consistencia por rol:** cambia el contenido y el acceso, no el lenguaje
   visual.
5. **Accesibilidad:** cada estado debe incluir texto y no depender solo del
   color.

## Colores

| Semántica | Token | Uso |
| --- | --- | --- |
| Fondo general | `--ds-color-bg-canvas` | Fondo de la aplicación |
| Superficie | `--ds-color-bg-surface` | Tarjetas, paneles y formularios |
| Texto principal | `--ds-color-text-primary` | Títulos y datos |
| Texto secundario | `--ds-color-text-secondary` | Descripciones |
| Borde | `--ds-color-border` | Separadores y contornos |
| Acción | `--ds-color-action` | Navegación activa y acción principal |
| Éxito | `--ds-color-success` | Disponible, entregado, confirmado |
| Advertencia | `--ds-color-warning` | Pendiente, bajo, requiere atención |
| Peligro | `--ds-color-danger` | Crítico, error, eliminación |
| Información | `--ds-color-info` | Procesos informativos |

Las variantes `*-subtle` se usan como fondos. Los colores sólidos se reservan
para texto, iconos, indicadores y acciones.

## Tipografía

- Familia: `--ds-font-family-sans`.
- Display: 27–68 px, exclusivamente para login y comunicación destacada.
- Título de página: 22 px.
- Título de tarjeta: 13–16 px.
- Texto de interfaz: 9–12 px.
- Metadatos: 7–8 px.
- Pesos permitidos: 400, 500, 600 y 700.

Los títulos usan interlineado corto. Descripciones y ayudas usan interlineado
normal o relajado.

## Espaciado

La escala usa una base de 4 px:

```text
1 = 4px   2 = 8px   3 = 12px   4 = 16px
5 = 20px  6 = 24px  7 = 28px   8 = 32px
10 = 40px 12 = 48px
```

No se deben crear valores nuevos si uno de estos tokens resuelve el caso.

## Bordes, radios y sombras

- Borde estándar: `--ds-border-width`.
- Radio XS, 6 px: elementos pequeños.
- Radio SM, 8 px: etiquetas y controles compactos.
- Radio MD, 10 px: campos y botones.
- Radio LG, 12 px: tarjetas pequeñas.
- Radio XL, 15 px: paneles principales.
- Radio full: avatares y etiquetas.
- Sombra SM: superficies ordinarias.
- Sombra MD: superficies interactivas.
- Sombra action: marca y acciones destacadas.

## Controles

| Tamaño | Token | Uso |
| --- | --- | --- |
| Pequeño | `--ds-control-height-sm` | Acciones secundarias compactas |
| Medio | `--ds-control-height-md` | Campos y filtros |
| Grande | `--ds-control-height-lg` | Login y acción principal |

Estados obligatorios:

- Default.
- Hover: elevación sutil de 1 px.
- Active: vuelve al plano base.
- Focus: anillo `--ds-focus-ring`.
- Disabled: opacidad reducida y cursor bloqueado.
- Loading: indicador visual y acción deshabilitada.

## Menús desplegables

Dropdowns, multiselects, comboboxes y accordions comparten el lenguaje del
dashboard:

- Superficie blanca y borde semántico.
- Radio MD o LG.
- Sombra MD para el panel flotante.
- Acción sutil en hover y selección.
- Check textual en la opción seleccionada.
- Foco mediante `--ds-focus-ring`.
- Chips azules para selecciones múltiples.
- Opciones de al menos 44 px de alto.

Los paneles de opciones, incluso cuando Gradio los monta fuera del contenedor
principal, deben conservar estos estilos. No se aceptan menús con apariencia
genérica del navegador salvo las limitaciones de un `select` nativo.

## Etiquetas de estado

Usar `status_badge()` con uno de estos tonos:

- `success`: disponible, confirmado, entregado.
- `warning`: pendiente, bajo, en revisión.
- `danger`: crítico, error, cancelado.
- `info`: procesando, transferencia, informativo.
- `neutral`: inactivo, borrador, archivado.

La etiqueta siempre debe incluir texto.

## Iconografía

La familia oficial es outline, trazo 1.8, extremos redondeados y `viewBox`
24 × 24. Se genera con `icon()` y `IconName`.

No se deben introducir emojis como iconos ni mezclar familias filled y outline.
Los iconos decorativos usan `aria-hidden`; los iconos que comunican una acción
requieren `label`.

## Tarjetas

Usar `card()` o las clases:

- `ds-card`: superficie predeterminada.
- `ds-card--muted`: contenido secundario.
- `ds-card--interactive`: elemento navegable o seleccionable.
- `ds-card--metric`: indicador numérico.

Una tarjeta no sustituye un diálogo, menú o alerta.

## Tablas

- `data-table`: variante predeterminada.
- `data-table--compact`: auditoría y alta densidad.
- `data-table--comfortable`: catálogos o lectura prolongada.
- `managed-data-table`: tabla con orden, paginación, selección y acciones.

Encabezados con fondo sutil, texto secundario y peso semibold. Los estados se
representan con etiquetas, no solo con color de celda.

Las tablas operativas deben usar el patrón de `inventory_ui/tables.py`:
encabezado fijo, filtros activos visibles, columnas configurables, acciones
masivas, menú por registro, exportación y equivalente móvil. La documentación
completa está en `docs/tables.md`.

## Formularios

- `form-card--compact`: filtros y edición rápida.
- `form-card--comfortable`: altas y operaciones de varios campos.
- `form-required`: campo obligatorio con indicador visible.
- `form-disabled`: valor administrado por el sistema y no editable.
- `form-autocomplete`: selector con filtrado o valor personalizado.
- `form-validation`: mensaje de error situado debajo del campo.
- `form-counter`: contador asociado a texto de longitud limitada.

Orden recomendado:

1. Identificación.
2. Datos principales.
3. Relaciones.
4. Notas.
5. Resumen y acción.

La acción primaria se coloca al final. Cancelar o volver utiliza variante
secundaria.

Los procesos con productos múltiples usan tres pasos: datos generales,
partidas y revisión. Deben permitir guardar borrador en cualquier etapa,
agregar o retirar partidas y mostrar un resumen completo antes de confirmar.
La referencia funcional está en los formularios de movimientos y solicitudes
definidos en `inventory_ui/forms.py`.

## Responsive

- Escritorio: sidebar fija y cuatro métricas por fila.
- Tablet: dos métricas por fila y paneles apilables.
- Móvil: navegación en dos columnas, una métrica por fila y formularios
  verticales.

Las tablas pueden desplazarse horizontalmente sin reducir el texto a tamaños
ilegibles.

## Extensión del sistema

Antes de crear un nuevo valor o componente:

1. Buscar un token o primitiva existente.
2. Componer primitivas existentes.
3. Añadir una variante semántica.
4. Crear un componente nuevo solo si los pasos anteriores no resuelven el caso.

Cada extensión debe actualizar este documento, la pantalla **Sistema UI** y sus
pruebas.
