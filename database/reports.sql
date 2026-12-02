-- REPORTE 1: valuación de inventario.
SELECT warehouse, category, SUM(quantity) AS units,
       SUM(inventory_value) AS inventory_value
FROM v_inventory_status
WHERE warehouse_id = COALESCE(%(warehouse_id)s, warehouse_id)
GROUP BY warehouse, category
ORDER BY warehouse, inventory_value DESC;

-- REPORTE 2: kardex.
SELECT folio, created_at, kind, source_warehouse, target_warehouse,
       sku, product_name, quantity, unit_cost, line_total
FROM v_movement_detail
WHERE (%(sku)s = '' OR sku = %(sku)s)
  AND created_at BETWEEN %(start_at)s AND %(end_at)s
ORDER BY created_at, folio;

-- REPORTE 3: rotación y cobertura.
SELECT i.sku, i.product_name, i.warehouse, i.quantity,
       fn_product_rotation(i.product_id, %(days)s) AS rotation,
       CASE
           WHEN fn_product_rotation(i.product_id, %(days)s) = 0 THEN NULL
           ELSE ROUND(i.quantity / fn_product_rotation(i.product_id, %(days)s), 2)
       END AS coverage_days,
       i.stock_status
FROM v_inventory_status i
ORDER BY rotation DESC, i.product_name;
