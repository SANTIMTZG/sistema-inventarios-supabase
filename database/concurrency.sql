-- DEMOSTRACIÓN 1: bloqueo pesimista y READ COMMITTED.
-- Ejecutar el bloque A en una sesión y, antes del COMMIT, el bloque B en otra.
-- La sesión B espera el bloqueo; nunca se produce existencia negativa.

-- Sesión A
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;
SELECT quantity FROM inventory_balance
WHERE warehouse_id = 1 AND product_id = 1 FOR UPDATE;
CALL register_stock_change(1, 1, -5);
SELECT pg_sleep(5);
COMMIT;

-- Sesión B
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;
CALL register_stock_change(1, 1, -5);
COMMIT;

-- DEMOSTRACIÓN 2: SERIALIZABLE evita actualizaciones incompatibles.
-- Ejecutar ambos bloques simultáneamente. Una sesión puede recibir
-- SQLSTATE 40001 y debe reintentarse desde la aplicación.

-- Sesión A
BEGIN TRANSACTION ISOLATION LEVEL SERIALIZABLE;
SELECT SUM(quantity) FROM inventory_balance WHERE warehouse_id = 1;
UPDATE inventory_balance SET reserved_quantity = reserved_quantity + 1
WHERE warehouse_id = 1 AND product_id = 2;
SELECT pg_sleep(5);
COMMIT;

-- Sesión B
BEGIN TRANSACTION ISOLATION LEVEL SERIALIZABLE;
SELECT SUM(quantity) FROM inventory_balance WHERE warehouse_id = 1;
UPDATE inventory_balance SET reserved_quantity = reserved_quantity + 1
WHERE warehouse_id = 1 AND product_id = 3;
COMMIT;
