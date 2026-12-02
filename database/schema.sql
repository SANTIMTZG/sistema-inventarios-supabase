CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE role (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE app_user (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    role_id BIGINT NOT NULL REFERENCES role(id),
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(180) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE warehouse (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    address TEXT,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE category (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE product (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES category(id),
    sku VARCHAR(40) NOT NULL UNIQUE,
    name VARCHAR(160) NOT NULL,
    unit VARCHAR(30) NOT NULL,
    unit_cost NUMERIC(14, 2) NOT NULL CHECK (unit_cost >= 0),
    minimum_stock NUMERIC(14, 3) NOT NULL DEFAULT 0,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE supplier (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(160) NOT NULL,
    email VARCHAR(180),
    phone VARCHAR(30),
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE permission (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(80) NOT NULL UNIQUE,
    description VARCHAR(180) NOT NULL
);

CREATE TABLE role_permission (
    role_id BIGINT NOT NULL REFERENCES role(id) ON DELETE CASCADE,
    permission_id BIGINT NOT NULL REFERENCES permission(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TYPE movement_kind AS ENUM ('ENTRADA', 'SALIDA', 'AJUSTE', 'TRANSFERENCIA');

CREATE TABLE inventory_movement (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    folio VARCHAR(30) NOT NULL UNIQUE,
    kind movement_kind NOT NULL,
    source_warehouse_id BIGINT REFERENCES warehouse(id),
    target_warehouse_id BIGINT REFERENCES warehouse(id),
    created_by BIGINT NOT NULL REFERENCES app_user(id),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (source_warehouse_id IS NOT NULL OR target_warehouse_id IS NOT NULL),
    CHECK (source_warehouse_id IS DISTINCT FROM target_warehouse_id)
);

CREATE TABLE inventory_movement_item (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    movement_id BIGINT NOT NULL REFERENCES inventory_movement(id) ON DELETE RESTRICT,
    product_id BIGINT NOT NULL REFERENCES product(id),
    quantity NUMERIC(14, 3) NOT NULL CHECK (quantity > 0),
    unit_cost NUMERIC(14, 2) NOT NULL CHECK (unit_cost >= 0),
    UNIQUE (movement_id, product_id)
);

CREATE TABLE inventory_balance (
    warehouse_id BIGINT NOT NULL REFERENCES warehouse(id),
    product_id BIGINT NOT NULL REFERENCES product(id),
    quantity NUMERIC(14, 3) NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (warehouse_id, product_id)
);

CREATE TABLE audit_log (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT REFERENCES app_user(id),
    action VARCHAR(80) NOT NULL,
    entity VARCHAR(80) NOT NULL,
    entity_id BIGINT,
    details JSONB NOT NULL DEFAULT '{}'::JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX inventory_movement_created_at_idx ON inventory_movement(created_at DESC);
CREATE INDEX product_name_idx ON product(name);
CREATE INDEX inventory_balance_product_idx ON inventory_balance(product_id);

CREATE OR REPLACE FUNCTION available_stock(
    requested_product_id BIGINT,
    requested_warehouse_id BIGINT
) RETURNS NUMERIC
LANGUAGE SQL
STABLE
AS $$
    SELECT COALESCE((
        SELECT quantity
        FROM inventory_balance
        WHERE product_id = requested_product_id
          AND warehouse_id = requested_warehouse_id
    ), 0);
$$;

CREATE OR REPLACE PROCEDURE register_stock_change(
    requested_warehouse_id BIGINT,
    requested_product_id BIGINT,
    quantity_delta NUMERIC
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF quantity_delta = 0 THEN
        RAISE EXCEPTION 'La variación de existencias no puede ser cero';
    END IF;

    PERFORM 1
    FROM product
    WHERE id = requested_product_id AND active = TRUE
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'El producto no existe o está inactivo';
    END IF;

    INSERT INTO inventory_balance (warehouse_id, product_id, quantity)
    VALUES (requested_warehouse_id, requested_product_id, quantity_delta)
    ON CONFLICT (warehouse_id, product_id)
    DO UPDATE SET
        quantity = inventory_balance.quantity + EXCLUDED.quantity,
        updated_at = NOW();

    IF available_stock(requested_product_id, requested_warehouse_id) < 0 THEN
        RAISE EXCEPTION 'La operación dejaría existencias negativas';
    END IF;
END;
$$;

INSERT INTO role (name) VALUES ('Administrador'), ('Trabajador'), ('Cliente')
ON CONFLICT DO NOTHING;

INSERT INTO permission (code, description) VALUES
    ('PRODUCT_READ', 'Consultar productos y existencias'),
    ('PRODUCT_WRITE', 'Crear y modificar productos'),
    ('MOVEMENT_CREATE', 'Registrar movimientos de inventario'),
    ('REPORT_READ', 'Consultar y exportar reportes'),
    ('USER_ADMIN', 'Administrar usuarios y permisos')
ON CONFLICT DO NOTHING;

INSERT INTO role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM role AS r
CROSS JOIN permission AS p
WHERE r.name = 'Administrador'
ON CONFLICT DO NOTHING;

INSERT INTO role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM role AS r
JOIN permission AS p ON p.code IN ('PRODUCT_READ', 'MOVEMENT_CREATE', 'REPORT_READ')
WHERE r.name = 'Trabajador'
ON CONFLICT DO NOTHING;

INSERT INTO role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM role AS r
JOIN permission AS p ON p.code IN ('PRODUCT_READ')
WHERE r.name = 'Cliente'
ON CONFLICT DO NOTHING;
