# Navegación global

La navegación se implementa en `inventory_ui/navigation.py` y se conecta a los
shells por rol desde `inventory_ui/application.py`.

## Estructura

Cada rol comparte el mismo patrón:

1. Sidebar de escritorio.
2. Toolbar global.
3. Breadcrumbs.
4. Contenido de la pantalla activa.
5. Navegación móvil.
6. Confirmación global de cierre de sesión.

El contenido y los accesos rápidos cambian según el rol, pero los componentes y
comportamientos permanecen iguales.

## Búsqueda global

- Se abre cuando la consulta tiene dos caracteres o más.
- Los resultados se agrupan visualmente por producto, movimiento y usuario.
- Los valores se escapan antes de mostrarse en HTML.
- En la etapa de backend, el proveedor de resultados podrá cambiar sin
  modificar la presentación.

## Centro de notificaciones

- El botón muestra un indicador cuando existen elementos nuevos.
- El panel contiene severidad, título, descripción y antigüedad.
- Los estados utilizan colores semánticos y texto.
- El panel puede cerrarse sin modificar la página activa.

## Menú de usuario

Incluye:

- Identidad y rol.
- Acceso a configuración.
- Cierre de sesión.

El cierre de sesión nunca se ejecuta directamente: primero abre un diálogo de
confirmación.

## Breadcrumbs

- La primera pantalla muestra `Rol / Inicio`.
- Las pantallas profundas muestran `Rol / Inicio / Pantalla`.
- La página actual usa texto principal.
- Los niveles anteriores usan texto secundario.

## Sidebar

- La página activa utiliza fondo de acción sutil y una barra lateral.
- Puede colapsarse a un rail de 58 px.
- El rail conserva marca, identidad y control para expandir.
- El estado colapsado es independiente para cada rol.
- En ventanas de poca altura, solo la lista de opciones se desplaza; la marca,
  la búsqueda y la cuenta permanecen visibles y completas.
- `Ayuda` y la referencia interna `Sistema UI` no ocupan espacio en el menú
  principal. `Configuración` permanece como la última opción, separada
  visualmente del flujo operativo.
- Administrador utiliza filas compactas de 44 px porque contiene más accesos.
  Trabajador y Cliente conservan el espaciado amplio de sus menús más cortos.

## Accesos rápidos

### Administrador

- Nuevo movimiento.
- Buscar producto.
- Generar reporte.
- Crear usuario.

### Trabajador

- Registrar entrada.
- Registrar salida.
- Nueva transferencia.
- Reportar incidencia.

### Cliente

- Nueva solicitud.
- Buscar producto.
- Ver historial.
- Editar perfil.

Los accesos actualizan en una operación la navegación lateral, móvil,
breadcrumbs y contenido visible.

## Navegación móvil

Por debajo de 700 px:

- Se ocultan sidebar y rail.
- Aparece una barra inferior fija.
- Las opciones tienen desplazamiento horizontal.
- La pantalla activa mantiene el mismo indicador semántico.
- El contenido reserva espacio inferior para evitar que la barra lo cubra.

## Accesibilidad

- Los paneles disponen de controles explícitos de cierre.
- El foco utiliza el anillo global del sistema de diseño.
- Los botones tienen estados hover, active, focus y disabled.
- Los indicadores no dependen solo del color.
- Las transiciones de página no alteran la identidad del usuario.
