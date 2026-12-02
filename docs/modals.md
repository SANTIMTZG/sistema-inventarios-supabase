# Modales y confirmaciones

Los diálogos reutilizables se definen en `inventory_ui/dialogs.py`. La galería
interactiva está disponible para administradores en `Sistema UI`.

Todos los componentes son demostraciones frontend. Confirmar una acción cierra
el diálogo y muestra un mensaje local; no elimina, confirma ni modifica datos
persistentes.

## Anatomía

Cada modal incluye:

1. Eyebrow que clasifica la operación.
2. Icono y tono semántico.
3. Título explícito en forma de acción o pregunta.
4. Descripción breve de consecuencias.
5. Contexto del registro o la transacción.
6. Acción segura para cancelar.
7. Acción primaria con verbo y objeto específicos.

Los cierres mediante botón superior y acción secundaria comparten el mismo
comportamiento. Las acciones destructivas utilizan el tono de peligro; las
advertencias y reversiones usan advertencia; commit y resolución usan éxito.

## Variantes

- **Confirmar eliminación:** identifica el registro, explica el impacto y pide
  escribir una palabra de confirmación.
- **Confirmar desactivación:** conserva historial y aclara qué acceso se pierde.
- **Confirmar movimiento:** resume tipo, destino, partidas y cantidades.
- **Confirmar commit:** muestra el identificador y las operaciones preparadas.
- **Confirmar rollback:** explica el estado estable y solicita un motivo.
- **Cancelar solicitud:** presenta avance, motivo y comentario para almacén.
- **Revertir movimiento:** compara movimiento original y compensatorio.
- **Cerrar incidencia:** exige resultado, notas y verificación del conteo.
- **Cambios sin guardar:** enumera campos modificados y ofrece guardar,
  descartar o seguir editando.
- **Vista rápida:** muestra estado, métricas y existencias sin cambiar de ruta.

## Accesibilidad y comportamiento

- Los títulos y consecuencias no dependen únicamente del color.
- El foco usa el anillo global del sistema de diseño.
- El fondo bloquea visualmente el contexto inferior.
- En móvil, el modal ocupa el ancho disponible, el contenido puede desplazarse
  y las acciones se apilan para conservar objetivos táctiles legibles.
- Las etiquetas de acción evitan confirmaciones ambiguas como “Sí” o “Aceptar”.
