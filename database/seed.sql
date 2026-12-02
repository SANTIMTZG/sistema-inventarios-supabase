BEGIN;

INSERT INTO role (name, description, permissions) VALUES
('Administrador', 'Control total del sistema', '{"catalogs":true,"users":true,"movements":true,"reports":true}'::jsonb),
('Trabajador', 'Operación diaria de almacén', '{"movements":true,"inventory":true,"incidents":true}'::jsonb),
('Cliente', 'Consulta y solicitudes de material', '{"catalog":true,"requests":true}'::jsonb)
ON CONFLICT (name) DO UPDATE SET permissions = EXCLUDED.permissions;

INSERT INTO warehouse (code, name, address, capacity) VALUES
('ALM-001', 'Central', 'Av. Industria 100', 20000),
('ALM-002', 'Norte', 'Parque Norte 220', 12000),
('ALM-003', 'Sur', 'Corredor Sur 310', 9000)
ON CONFLICT (code) DO NOTHING;

INSERT INTO category (code, name, description) VALUES
('CAT-001', 'Herramientas', 'Herramientas manuales y eléctricas'),
('CAT-002', 'Seguridad', 'Equipo de protección personal'),
('CAT-003', 'Materiales', 'Materiales y consumibles'),
('CAT-004', 'Eléctrico', 'Material eléctrico'),
('CAT-005', 'Plomería', 'Conexiones y tubería'),
('CAT-006', 'Limpieza', 'Insumos de limpieza'),
('CAT-007', 'Empaque', 'Material de empaque'),
('CAT-008', 'Refacciones', 'Refacciones y componentes')
ON CONFLICT (code) DO NOTHING;

INSERT INTO supplier (code, business_name, email, phone)
SELECT
    'PRV-' || LPAD(n::text, 3, '0'),
    'Proveedor industrial ' || n,
    'proveedor' || n || '@example.com',
    '+52 55 ' || LPAD((10000000 + n)::text, 8, '0')
FROM generate_series(1, 30) AS n
ON CONFLICT (code) DO NOTHING;

INSERT INTO app_user (role_id, warehouse_id, full_name, email, password_hash)
SELECT r.id, NULL, 'Lucía Herrera', 'admin@almacen.com', crypt('Admin123!', gen_salt('bf'))
FROM role r WHERE r.name = 'Administrador'
ON CONFLICT (email) DO UPDATE SET password_hash = EXCLUDED.password_hash, active = TRUE;

INSERT INTO app_user (role_id, warehouse_id, full_name, email, password_hash)
SELECT r.id, w.id, 'Diego Santos', 'operador@almacen.com', crypt('Operador123!', gen_salt('bf'))
FROM role r CROSS JOIN warehouse w
WHERE r.name = 'Trabajador' AND w.code = 'ALM-001'
ON CONFLICT (email) DO UPDATE SET password_hash = EXCLUDED.password_hash, active = TRUE;

INSERT INTO app_user (role_id, warehouse_id, full_name, email, password_hash)
SELECT r.id, NULL, 'Sofía Moreno', 'cliente@almacen.com', crypt('Cliente123!', gen_salt('bf'))
FROM role r WHERE r.name = 'Cliente'
ON CONFLICT (email) DO UPDATE SET password_hash = EXCLUDED.password_hash, active = TRUE;

INSERT INTO app_user (role_id, warehouse_id, full_name, email, password_hash)
SELECT
    r.id,
    CASE WHEN r.name = 'Trabajador' THEN ((n - 1) % 3) + 1 ELSE NULL END,
    CASE r.name
        WHEN 'Administrador' THEN 'Administrador ' || n
        WHEN 'Trabajador' THEN 'Operador ' || n
        ELSE 'Cliente ' || n
    END,
    LOWER(r.name) || n || '@example.com',
    crypt('Demo123!', gen_salt('bf'))
FROM generate_series(1, 60) n
JOIN role r ON r.id = ((n - 1) % 3) + 1
ON CONFLICT (email) DO NOTHING;

INSERT INTO product
    (category_id, supplier_id, sku, name, description, unit, unit_cost, minimum_stock)
SELECT
    ((n - 1) % 8) + 1,
    ((n - 1) % 30) + 1,
    'SKU-' || LPAD(n::text, 5, '0'),
    'Producto de inventario ' || n,
    'Registro de prueba generado para evaluación académica',
    CASE n % 4 WHEN 0 THEN 'Pieza' WHEN 1 THEN 'Caja' WHEN 2 THEN 'Litro' ELSE 'Metro' END,
    ROUND((15 + (n * 7.35) % 2500)::numeric, 2),
    5 + (n % 30)
FROM generate_series(1, 350) n
ON CONFLICT (sku) DO NOTHING;

INSERT INTO inventory_balance (warehouse_id, product_id, quantity, reserved_quantity)
SELECT
    w.id,
    p.id,
    10 + ((p.id * w.id * 17) % 220),
    ((p.id + w.id) % 7)
FROM warehouse w
CROSS JOIN product p
ON CONFLICT (warehouse_id, product_id) DO UPDATE
SET quantity = EXCLUDED.quantity,
    reserved_quantity = LEAST(EXCLUDED.reserved_quantity, EXCLUDED.quantity);

INSERT INTO inventory_movement
    (folio, kind, source_warehouse_id, target_warehouse_id, created_by, notes, confirmed_at, created_at)
SELECT
    'MOV-' || LPAD(n::text, 6, '0'),
    CASE n % 4 WHEN 0 THEN 'ENTRADA' WHEN 1 THEN 'SALIDA' WHEN 2 THEN 'AJUSTE' ELSE 'TRANSFERENCIA' END,
    CASE WHEN n % 4 IN (1,2,3) THEN ((n - 1) % 3) + 1 ELSE NULL END,
    CASE WHEN n % 4 = 0 THEN ((n - 1) % 3) + 1
         WHEN n % 4 = 3 THEN (n % 3) + 1 ELSE NULL END,
    1 + (n % 3),
    'Movimiento de prueba ' || n,
    NOW() - make_interval(hours => n),
    NOW() - make_interval(hours => n)
FROM generate_series(1, 240) n
ON CONFLICT (folio) DO NOTHING;

INSERT INTO inventory_movement_item (movement_id, product_id, quantity, unit_cost)
SELECT
    m.id,
    ((m.id * 13 - 1) % 350) + 1,
    1 + (m.id % 20),
    p.unit_cost
FROM inventory_movement m
JOIN product p ON p.id = ((m.id * 13 - 1) % 350) + 1
ON CONFLICT (movement_id, product_id) DO NOTHING;

INSERT INTO material_request
    (folio, requested_by, warehouse_id, status, priority, required_at, notes, created_at)
SELECT
    'SOL-' || LPAD(n::text, 6, '0'),
    3,
    ((n - 1) % 3) + 1,
    CASE n % 5 WHEN 0 THEN 'ENTREGADA' WHEN 1 THEN 'ENVIADA'
         WHEN 2 THEN 'APROBADA' WHEN 3 THEN 'PREPARACION' ELSE 'CANCELADA' END,
    CASE n % 4 WHEN 0 THEN 'BAJA' WHEN 1 THEN 'MEDIA' WHEN 2 THEN 'ALTA' ELSE 'URGENTE' END,
    NOW() + make_interval(days => (n % 20)),
    'Solicitud de prueba ' || n,
    NOW() - make_interval(days => (n % 120))
FROM generate_series(1, 180) n
ON CONFLICT (folio) DO NOTHING;

INSERT INTO material_request_item (request_id, product_id, quantity, supplied_quantity)
SELECT
    r.id,
    ((r.id * 19 - 1) % 350) + 1,
    1 + (r.id % 15),
    CASE WHEN r.status = 'ENTREGADA' THEN 1 + (r.id % 15) ELSE 0 END
FROM material_request r
ON CONFLICT (request_id, product_id) DO NOTHING;

INSERT INTO incident
    (folio, product_id, warehouse_id, reported_by, assigned_to, incident_type, priority, status, description, created_at)
SELECT
    'INC-' || LPAD(n::text, 6, '0'),
    ((n * 23 - 1) % 350) + 1,
    ((n - 1) % 3) + 1,
    2,
    2,
    CASE n % 3 WHEN 0 THEN 'Diferencia de inventario'
         WHEN 1 THEN 'Producto dañado' ELSE 'Ubicación incorrecta' END,
    CASE n % 4 WHEN 0 THEN 'BAJA' WHEN 1 THEN 'MEDIA' WHEN 2 THEN 'ALTA' ELSE 'URGENTE' END,
    CASE n % 4 WHEN 0 THEN 'ABIERTA' WHEN 1 THEN 'ASIGNADA'
         WHEN 2 THEN 'REVISION' ELSE 'RESUELTA' END,
    'Incidencia de prueba para validación ' || n,
    NOW() - make_interval(hours => n)
FROM generate_series(1, 120) n
ON CONFLICT (folio) DO NOTHING;

INSERT INTO audit_log (user_id, action, entity, entity_id, details, created_at)
SELECT
    1 + (n % 3),
    CASE n % 4 WHEN 0 THEN 'CREAR' WHEN 1 THEN 'CONSULTAR'
         WHEN 2 THEN 'MODIFICAR' ELSE 'REGISTRAR' END,
    CASE n % 3 WHEN 0 THEN 'product' WHEN 1 THEN 'inventory_movement' ELSE 'material_request' END,
    n,
    jsonb_build_object('seed', true, 'secuencia', n),
    NOW() - make_interval(minutes => n)
FROM generate_series(1, 300) n;

COMMIT;
