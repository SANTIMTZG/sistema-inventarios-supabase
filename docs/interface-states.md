# Estados de interfaz

El sistema unificado vive en `inventory_ui/feedback.py`. Cada shell de rol
incluye un `screen_state_host()` global para mostrar estados que afectan la
pantalla completa sin cambiar su estructura.

La galería interactiva está disponible en **Administrador → Sistema UI**.

## Niveles de aplicación

### Pantalla

Se usa para carga inicial, error general, acceso denegado, sesión vencida y
error de conexión. El estado reemplaza o precede el contenido principal y
ofrece una acción de recuperación cuando existe.

### Sección o tabla

Tabla vacía y sin resultados ocupan el área que normalmente contiene datos.
Una tabla vacía indica que todavía no existen registros; sin resultados indica
que la búsqueda o los filtros no encontraron coincidencias.

El inventario ya alterna entre tabla y estado sin resultados al cambiar sus
filtros.

### Operación o registro

Los estados exitoso, parcial, solo lectura e inactivo pueden mostrarse en
formato compacto dentro de formularios y detalles:

- Las confirmaciones frontend utilizan operación exitosa.
- La ficha de producto del cliente muestra modo de solo lectura.
- La solicitud en preparación muestra operación parcial.
- El estado de registro inactivo está disponible para perfiles eliminados o
  desactivados.

### Campo

Los errores de validación permanecen debajo del campo relacionado. El login y
los formularios operativos usan el mismo tono y estructura semántica.

## Catálogo

- **Cargando:** indica que la consulta continúa activa.
- **Tabla vacía:** no existen registros todavía.
- **Sin resultados:** existen datos, pero no coinciden con filtros.
- **Error general:** fallo inesperado sin cambios aplicados.
- **Error de validación:** uno o más campos requieren corrección.
- **Acceso denegado:** el rol no cuenta con permiso.
- **Sesión vencida:** solicita autenticarse nuevamente.
- **Error de conexión:** conserva contexto y permite reintentar.
- **Operación exitosa:** confirma el resultado y la auditoría.
- **Parcialmente completada:** informa cantidades procesadas y pendientes.
- **Solo lectura:** explica por qué no hay acciones de edición.
- **Registro eliminado o desactivado:** conserva trazabilidad y ofrece
  auditoría o restauración según permisos.

## Reglas de contenido

1. Explicar qué ocurrió.
2. Indicar si los datos cambiaron o están protegidos.
3. Proponer una acción concreta de recuperación.
4. Evitar culpar al usuario.
5. No depender únicamente del color o del icono.
6. Usar acciones específicas, como “Reintentar conexión”, en lugar de
   “Aceptar”.

## Responsive

En móvil, icono, contenido y acciones se apilan. Los estados conservan el ancho
del contenedor y los botones ocupan todo el ancho disponible.
