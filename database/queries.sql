-- Q01. Inventario filtrado por texto, almacén y estado.
SELECT * FROM v_inventory_status
WHERE (%(search)s = '' OR sku ILIKE %(term)s OR product_name ILIKE %(term)s)
  AND (%(warehouse_id)s IS NULL OR warehouse_id = %(warehouse_id)s)
  AND (%(status)s = 'Todos' OR stock_status = %(status)s)
ORDER BY product_name, warehouse;

-- Q02. Productos por debajo del mínimo.
SELECT sku, product_name, warehouse, quantity, minimum_stock
FROM v_inventory_status
WHERE quantity <= minimum_stock
ORDER BY quantity / NULLIF(minimum_stock, 0);

-- Q03. Valor total del inventario por almacén.
SELECT warehouse, SUM(inventory_value) AS total_value
FROM v_inventory_status GROUP BY warehouse ORDER BY total_value DESC;

-- Q04. Valor por categoría.
SELECT category, SUM(inventory_value) AS total_value
FROM v_inventory_status GROUP BY category ORDER BY total_value DESC;

-- Q05. Existencias disponibles por almacén.
SELECT warehouse, SUM(available_quantity) AS available_units
FROM v_inventory_status GROUP BY warehouse ORDER BY warehouse;

-- Q06. Movimientos parametrizados por periodo.
SELECT * FROM v_movement_detail
WHERE created_at BETWEEN %(start_at)s AND %(end_at)s
ORDER BY created_at DESC;

-- Q07. Kardex de un producto.
SELECT created_at, folio, kind, source_warehouse, target_warehouse, quantity, line_total
FROM v_movement_detail
WHERE sku = %(sku)s ORDER BY created_at;

-- Q08. Movimientos por tipo.
SELECT kind, COUNT(DISTINCT id) AS movement_count, SUM(quantity) AS units
FROM v_movement_detail GROUP BY kind ORDER BY movement_count DESC;

-- Q09. Actividad diaria.
SELECT DATE(created_at) AS movement_date, kind, SUM(quantity) AS units
FROM v_movement_detail
WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(created_at), kind ORDER BY movement_date;

-- Q10. Productos con mayor rotación.
SELECT p.sku, p.name, fn_product_rotation(p.id, %(days)s) AS rotation
FROM product p WHERE p.active = TRUE
ORDER BY rotation DESC LIMIT %(limit)s;

-- Q11. Solicitudes activas.
SELECT * FROM v_request_summary
WHERE status NOT IN ('ENTREGADA', 'CANCELADA')
ORDER BY priority DESC, created_at;

-- Q12. Cumplimiento de solicitudes.
SELECT folio, requested_units, supplied_units,
       ROUND(supplied_units * 100 / NULLIF(requested_units, 0), 2) AS progress
FROM v_request_summary ORDER BY created_at DESC;

-- Q13. Solicitudes por cliente.
SELECT requested_by, COUNT(*) AS requests,
       COUNT(*) FILTER (WHERE status = 'ENTREGADA') AS delivered
FROM v_request_summary GROUP BY requested_by ORDER BY requests DESC;

-- Q14. Incidencias abiertas por prioridad.
SELECT priority, COUNT(*) AS incident_count
FROM incident WHERE status NOT IN ('RESUELTA', 'CERRADA')
GROUP BY priority ORDER BY incident_count DESC;

-- Q15. Tiempo promedio de resolución de incidencias.
SELECT incident_type,
       AVG(updated_at - created_at) FILTER (WHERE status IN ('RESUELTA', 'CERRADA')) AS average_resolution
FROM incident GROUP BY incident_type;

-- Q16. Usuarios activos por rol.
SELECT r.name AS role, COUNT(*) AS active_users
FROM app_user u JOIN role r ON r.id = u.role_id
WHERE u.active = TRUE GROUP BY r.name ORDER BY r.name;

-- Q17. Actividad de auditoría por usuario.
SELECT u.full_name, COUNT(*) AS actions, MAX(a.created_at) AS last_action
FROM audit_log a LEFT JOIN app_user u ON u.id = a.user_id
WHERE a.created_at >= %(start_at)s
GROUP BY u.full_name ORDER BY actions DESC;

-- Q18. Proveedores con mayor valor de productos.
SELECT s.business_name, COUNT(p.id) AS products, SUM(p.unit_cost) AS catalog_value
FROM supplier s JOIN product p ON p.supplier_id = s.id
WHERE s.active = TRUE AND p.active = TRUE
GROUP BY s.business_name ORDER BY catalog_value DESC;

-- Q19. Capacidad utilizada por almacén.
SELECT w.name, w.capacity, SUM(b.quantity) AS units,
       ROUND(SUM(b.quantity) * 100 / NULLIF(w.capacity, 0), 2) AS occupancy
FROM warehouse w JOIN inventory_balance b ON b.warehouse_id = w.id
GROUP BY w.id ORDER BY occupancy DESC;

-- Q20. Indicadores del dashboard.
SELECT
    fn_inventory_value(NULL) AS inventory_value,
    SUM(quantity) AS available_units,
    COUNT(*) FILTER (WHERE quantity <= minimum_stock) AS low_stock_products,
    (SELECT COUNT(*) FROM inventory_movement WHERE created_at >= CURRENT_DATE) AS movements_today
FROM v_inventory_status;
