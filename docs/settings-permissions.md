# Configuración y permisos

El centro se implementa en `inventory_ui/settings.py` y reemplaza la
configuración genérica de los tres roles. Todo cambio permanece como
comportamiento frontend.

## Matriz rol–permiso

La matriz compara consultar, crear, editar y eliminar por módulo, además del
alcance efectivo. El administrador puede cambiar entre Administrador,
Trabajador y Cliente; los demás roles ven sus permisos en modo de solo lectura.

## Asignación de almacenes

Cada asignación muestra código, almacén, alcance y tipo de relación. El
administrador puede seleccionar almacenes; trabajador y cliente reciben una
vista no editable de sus asignaciones efectivas.

## Mínimos y máximos

La pestaña administrativa incluye métricas de cobertura, tabla por producto y
almacén, estado frente al rango y un formulario para modificar límites.

## Tipos de movimiento

Entrada, salida, transferencia y ajuste muestran descripción, estado y efecto
operativo. También existe un formulario para tipos personalizados con código,
efecto en existencias y autorización requerida.

## Reglas de operación

Las reglas cubren:

- Bloqueo de salidas sin existencia.
- Advertencias de mínimo.
- Transferencias al mismo almacén.
- Lotes para productos controlados.
- Autorización por monto o cantidad.
- Rol autorizador.

## Preferencias de notificación

Cada rol puede elegir eventos, canales, frecuencia y horario de no molestar.
Los eventos predeterminados se ajustan al contexto del rol.

## Seguridad de cuenta

La vista resume nivel de protección, rol, último cambio, acceso reciente e
intentos fallidos. Incluye alertas de inicio, confirmación de operaciones y
autenticación en dos pasos.

## Cambio de contraseña

El formulario solicita contraseña actual, nueva contraseña y confirmación.
Muestra fortaleza en tiempo real y valida longitud y coincidencia antes de
mostrar confirmación frontend.

## Sesiones activas

Cada dispositivo indica navegador, sistema, ubicación y última actividad. La
sesión actual se distingue de las demás; se ofrecen cierre individual y cierre
de todas las otras sesiones.

## Responsive

Matrices y tablas conservan desplazamiento. Paneles divididos, reglas,
notificaciones y seguridad se apilan en tablet. En móvil, selectores de rol,
tipos de movimiento, métricas y datos de seguridad usan una sola columna.
