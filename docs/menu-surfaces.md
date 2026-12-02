# Menús y superficies desplegables

Los estilos globales están en `static/styles.css` y se aplican a los
componentes Gradio sin necesidad de clases por pantalla.

## Componentes cubiertos

- Dropdown.
- Dropdown con autocompletado.
- Multiselect y sus chips.
- Listas con `role="listbox"`.
- Opciones con `role="option"`.
- Select nativo como fallback.
- Accordions abiertos y cerrados.
- Centro de notificaciones.
- Menú de usuario.
- Resultados de búsqueda global.

## Disparador

El campo conserva fondo de superficie, borde del sistema, radio MD y altura de
44 px. Hover cambia el borde a acción. Cuando está expandido o contiene foco,
utiliza el anillo global.

## Panel

El panel utiliza:

- Superficie blanca.
- Borde semántico.
- Radio LG.
- Sombra MD.
- Separación interna de 8 px.
- Alto máximo con scrollbar estilizado.
- Capa superior a toolbars, tablas y contenido.

## Opciones

Cada opción tiene un área mínima de 44 px. Hover y foco utilizan fondo de
acción sutil. La opción seleccionada añade peso semibold y un check visible,
por lo que no depende solo del color. Las opciones deshabilitadas reducen
opacidad y muestran cursor bloqueado.

## Multiselección

Las selecciones múltiples se representan como chips de acción con borde, fondo
sutil y botón de cierre circular.

## Accordions

El encabezado de accordion utiliza la misma superficie. Al expandirse adopta
color y fondo de acción, mantiene foco visible y separa el contenido mediante
un borde.

## Responsive

Los paneles conservan un máximo de altura y scroll interno. En tablet y móvil,
los triggers y opciones respetan el área táctil mínima global de 44 px.
