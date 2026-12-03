BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS role (
    id SMALLSERIAL PRIMARY KEY,
    name VARCHAR(30) NOT NULL UNIQUE,
    description VARCHAR(180) NOT NULL,
    permissions JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS warehouse (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE,
    address VARCHAR(240),
    capacity NUMERIC(14,2) NOT NULL CHECK (capacity > 0),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS category (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(240),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS supplier (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    business_name VARCHAR(160) NOT NULL,
    email VARCHAR(160),
    phone VARCHAR(30),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS app_user (
    id BIGSERIAL PRIMARY KEY,
    role_id SMALLINT NOT NULL REFERENCES role(id),
    warehouse_id BIGINT REFERENCES warehouse(id),
    full_name VARCHAR(160) NOT NULL,
    email VARCHAR(180) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS product (
    id BIGSERIAL PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES category(id),
    supplier_id BIGINT REFERENCES supplier(id),
    sku VARCHAR(40) NOT NULL UNIQUE,
    name VARCHAR(160) NOT NULL,
    description TEXT,
    unit VARCHAR(30) NOT NULL,
    unit_cost NUMERIC(14,2) NOT NULL CHECK (unit_cost >= 0),
    minimum_stock NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (minimum_stock >= 0),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inventory_balance (
    warehouse_id BIGINT NOT NULL REFERENCES warehouse(id),
    product_id BIGINT NOT NULL REFERENCES product(id),
    quantity NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    reserved_quantity NUMERIC(14,2) NOT NULL DEFAULT 0
        CHECK (reserved_quantity >= 0 AND reserved_quantity <= quantity),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (warehouse_id, product_id)
);

CREATE TABLE IF NOT EXISTS inventory_movement (
    id BIGSERIAL PRIMARY KEY,
    folio VARCHAR(30) NOT NULL UNIQUE,
    kind VARCHAR(20) NOT NULL
        CHECK (kind IN ('ENTRADA', 'SALIDA', 'AJUSTE', 'TRANSFERENCIA')),
    status VARCHAR(20) NOT NULL DEFAULT 'CONFIRMADO'
        CHECK (status IN ('BORRADOR', 'PENDIENTE', 'CONFIRMADO', 'CANCELADO')),
    source_warehouse_id BIGINT REFERENCES warehouse(id),
    target_warehouse_id BIGINT REFERENCES warehouse(id),
    created_by BIGINT NOT NULL REFERENCES app_user(id),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    confirmed_at TIMESTAMPTZ,
    CHECK (source_warehouse_id IS DISTINCT FROM target_warehouse_id)
);

CREATE TABLE IF NOT EXISTS inventory_movement_item (
    id BIGSERIAL PRIMARY KEY,
    movement_id BIGINT NOT NULL REFERENCES inventory_movement(id) ON DELETE CASCADE,
    product_id BIGINT NOT NULL REFERENCES product(id),
    quantity NUMERIC(14,2) NOT NULL CHECK (quantity > 0),
    unit_cost NUMERIC(14,2) NOT NULL CHECK (unit_cost >= 0),
    UNIQUE (movement_id, product_id)
);

CREATE TABLE IF NOT EXISTS material_request (
    id BIGSERIAL PRIMARY KEY,
    folio VARCHAR(30) NOT NULL UNIQUE,
    requested_by BIGINT NOT NULL REFERENCES app_user(id),
    warehouse_id BIGINT NOT NULL REFERENCES warehouse(id),
    status VARCHAR(24) NOT NULL DEFAULT 'BORRADOR'
        CHECK (status IN ('BORRADOR', 'ENVIADA', 'APROBADA', 'PREPARACION', 'ENTREGADA', 'CANCELADA')),
    priority VARCHAR(12) NOT NULL DEFAULT 'MEDIA'
        CHECK (priority IN ('BAJA', 'MEDIA', 'ALTA', 'URGENTE')),
    required_at TIMESTAMPTZ,
    notes TEXT,
    approved_by BIGINT REFERENCES app_user(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS material_request_item (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL REFERENCES material_request(id) ON DELETE CASCADE,
    product_id BIGINT NOT NULL REFERENCES product(id),
    quantity NUMERIC(14,2) NOT NULL CHECK (quantity > 0),
    supplied_quantity NUMERIC(14,2) NOT NULL DEFAULT 0
        CHECK (supplied_quantity >= 0 AND supplied_quantity <= quantity),
    UNIQUE (request_id, product_id)
);

-- Reservations created by the new workflow are tracked separately from legacy approvals.
ALTER TABLE material_request ADD COLUMN IF NOT EXISTS stock_reserved BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE material_request_item ADD COLUMN IF NOT EXISTS negotiated_unit_cost NUMERIC(14,2)
    CHECK (negotiated_unit_cost IS NULL OR negotiated_unit_cost >= 0);
ALTER TABLE app_user ADD COLUMN IF NOT EXISTS preferences JSONB NOT NULL DEFAULT '{}'::jsonb;

CREATE TABLE IF NOT EXISTS incident (
    id BIGSERIAL PRIMARY KEY,
    folio VARCHAR(30) NOT NULL UNIQUE,
    product_id BIGINT REFERENCES product(id),
    warehouse_id BIGINT NOT NULL REFERENCES warehouse(id),
    reported_by BIGINT NOT NULL REFERENCES app_user(id),
    assigned_to BIGINT REFERENCES app_user(id),
    incident_type VARCHAR(60) NOT NULL,
    priority VARCHAR(12) NOT NULL CHECK (priority IN ('BAJA', 'MEDIA', 'ALTA', 'URGENTE')),
    status VARCHAR(20) NOT NULL DEFAULT 'ABIERTA'
        CHECK (status IN ('ABIERTA', 'ASIGNADA', 'REVISION', 'RESUELTA', 'CERRADA')),
    description TEXT NOT NULL,
    resolution TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_log (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES app_user(id),
    action VARCHAR(40) NOT NULL,
    entity VARCHAR(80) NOT NULL,
    entity_id BIGINT,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_product_name ON product USING gin (to_tsvector('spanish', name));
CREATE INDEX IF NOT EXISTS idx_product_category ON product(category_id);
CREATE INDEX IF NOT EXISTS idx_balance_product ON inventory_balance(product_id);
CREATE INDEX IF NOT EXISTS idx_movement_created_at ON inventory_movement(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_request_status ON material_request(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_log(created_at DESC);

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := NOW();
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION fn_stock_available(
    p_warehouse_id BIGINT,
    p_product_id BIGINT
)
RETURNS NUMERIC
LANGUAGE sql
STABLE
AS $$
    SELECT COALESCE(quantity - reserved_quantity, 0)
    FROM inventory_balance
    WHERE warehouse_id = p_warehouse_id AND product_id = p_product_id;
$$;

CREATE OR REPLACE FUNCTION fn_inventory_value(p_warehouse_id BIGINT DEFAULT NULL)
RETURNS NUMERIC
LANGUAGE sql
STABLE
AS $$
    SELECT COALESCE(SUM(b.quantity * p.unit_cost), 0)
    FROM inventory_balance b
    JOIN product p ON p.id = b.product_id
    WHERE p.active = TRUE
      AND (p_warehouse_id IS NULL OR b.warehouse_id = p_warehouse_id);
$$;

CREATE OR REPLACE FUNCTION fn_product_rotation(
    p_product_id BIGINT,
    p_days INTEGER DEFAULT 30
)
RETURNS NUMERIC
LANGUAGE sql
STABLE
AS $$
    SELECT COALESCE(
        SUM(mi.quantity) FILTER (WHERE m.kind = 'SALIDA')
        / NULLIF(AVG(NULLIF(b.quantity, 0)), 0),
        0
    )
    FROM product p
    LEFT JOIN inventory_movement_item mi ON mi.product_id = p.id
    LEFT JOIN inventory_movement m
      ON m.id = mi.movement_id
     AND m.created_at >= NOW() - make_interval(days => p_days)
    LEFT JOIN inventory_balance b ON b.product_id = p.id
    WHERE p.id = p_product_id;
$$;

CREATE OR REPLACE PROCEDURE register_stock_change(
    p_warehouse_id BIGINT,
    p_product_id BIGINT,
    p_delta NUMERIC
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_current NUMERIC;
BEGIN
    INSERT INTO inventory_balance (warehouse_id, product_id, quantity)
    VALUES (p_warehouse_id, p_product_id, 0)
    ON CONFLICT (warehouse_id, product_id) DO NOTHING;

    SELECT quantity INTO v_current
    FROM inventory_balance
    WHERE warehouse_id = p_warehouse_id AND product_id = p_product_id
    FOR UPDATE;

    IF v_current + p_delta < 0 THEN
        RAISE EXCEPTION 'Existencia insuficiente para producto % en almacén %',
            p_product_id, p_warehouse_id;
    END IF;

    UPDATE inventory_balance
    SET quantity = quantity + p_delta, updated_at = NOW()
    WHERE warehouse_id = p_warehouse_id AND product_id = p_product_id;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_transfer_inventory(
    p_actor_id BIGINT,
    p_folio VARCHAR,
    p_source_id BIGINT,
    p_target_id BIGINT,
    p_product_id BIGINT,
    p_quantity NUMERIC
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_movement_id BIGINT;
BEGIN
    IF p_source_id = p_target_id OR p_quantity <= 0 THEN
        RAISE EXCEPTION 'Parámetros de transferencia inválidos';
    END IF;
    INSERT INTO inventory_movement
        (folio, kind, source_warehouse_id, target_warehouse_id, created_by, confirmed_at)
    VALUES (p_folio, 'TRANSFERENCIA', p_source_id, p_target_id, p_actor_id, NOW())
    RETURNING id INTO v_movement_id;
    INSERT INTO inventory_movement_item (movement_id, product_id, quantity, unit_cost)
    SELECT v_movement_id, id, p_quantity, unit_cost FROM product WHERE id = p_product_id;
    CALL register_stock_change(p_source_id, p_product_id, -p_quantity);
    CALL register_stock_change(p_target_id, p_product_id, p_quantity);
END;
$$;

CREATE OR REPLACE PROCEDURE sp_approve_request(
    p_request_id BIGINT,
    p_actor_id BIGINT
)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE material_request
    SET status = 'APROBADA', approved_by = p_actor_id, updated_at = NOW()
    WHERE id = p_request_id AND status = 'ENVIADA';
    IF NOT FOUND THEN
        RAISE EXCEPTION 'La solicitud no está disponible para aprobación';
    END IF;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_cancel_request(
    p_request_id BIGINT,
    p_actor_id BIGINT,
    p_reason TEXT
)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE material_request
    SET status = 'CANCELADA',
        notes = CONCAT_WS(E'\n', notes, 'Cancelada: ' || p_reason),
        updated_at = NOW()
    WHERE id = p_request_id AND status NOT IN ('ENTREGADA', 'CANCELADA');
    IF NOT FOUND THEN
        RAISE EXCEPTION 'La solicitud no puede cancelarse';
    END IF;
    INSERT INTO audit_log (user_id, action, entity, entity_id, details)
    VALUES (p_actor_id, 'CANCELAR', 'material_request', p_request_id,
            jsonb_build_object('motivo', p_reason));
END;
$$;

CREATE OR REPLACE FUNCTION validate_inventory_balance()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.quantity < 0 OR NEW.reserved_quantity < 0
       OR NEW.reserved_quantity > NEW.quantity THEN
        RAISE EXCEPTION 'Balance de inventario inválido';
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION audit_product_changes()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO audit_log (action, entity, entity_id, details)
    VALUES (
        TG_OP,
        'product',
        COALESCE(NEW.id, OLD.id),
        jsonb_build_object('antes', to_jsonb(OLD), 'despues', to_jsonb(NEW))
    );
    RETURN COALESCE(NEW, OLD);
END;
$$;

DROP TRIGGER IF EXISTS trg_product_updated_at ON product;
CREATE TRIGGER trg_product_updated_at
BEFORE UPDATE ON product
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_inventory_balance_validation ON inventory_balance;
CREATE TRIGGER trg_inventory_balance_validation
BEFORE INSERT OR UPDATE ON inventory_balance
FOR EACH ROW EXECUTE FUNCTION validate_inventory_balance();

DROP TRIGGER IF EXISTS trg_product_audit ON product;
CREATE TRIGGER trg_product_audit
AFTER INSERT OR UPDATE OR DELETE ON product
FOR EACH ROW EXECUTE FUNCTION audit_product_changes();

DROP TRIGGER IF EXISTS trg_request_updated_at ON material_request;
CREATE TRIGGER trg_request_updated_at
BEFORE UPDATE ON material_request
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_incident_updated_at ON incident;
CREATE TRIGGER trg_incident_updated_at
BEFORE UPDATE ON incident
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE OR REPLACE VIEW v_inventory_status AS
SELECT
    p.id AS product_id,
    p.sku,
    p.name AS product_name,
    c.name AS category,
    w.id AS warehouse_id,
    w.name AS warehouse,
    b.quantity,
    b.reserved_quantity,
    b.quantity - b.reserved_quantity AS available_quantity,
    p.minimum_stock,
    p.unit_cost,
    b.quantity * p.unit_cost AS inventory_value,
    CASE
        WHEN b.quantity = 0 THEN 'Agotado'
        WHEN b.quantity <= p.minimum_stock THEN 'Crítico'
        WHEN b.quantity <= p.minimum_stock * 1.5 THEN 'Bajo'
        ELSE 'Disponible'
    END AS stock_status
FROM inventory_balance b
JOIN product p ON p.id = b.product_id
JOIN category c ON c.id = p.category_id
JOIN warehouse w ON w.id = b.warehouse_id
WHERE p.active = TRUE AND w.active = TRUE;

CREATE OR REPLACE VIEW v_movement_detail AS
SELECT
    m.id,
    m.folio,
    m.kind,
    m.status,
    sw.name AS source_warehouse,
    tw.name AS target_warehouse,
    u.full_name AS created_by,
    p.sku,
    p.name AS product_name,
    mi.quantity,
    mi.unit_cost,
    mi.quantity * mi.unit_cost AS line_total,
    m.created_at
FROM inventory_movement m
JOIN app_user u ON u.id = m.created_by
JOIN inventory_movement_item mi ON mi.movement_id = m.id
JOIN product p ON p.id = mi.product_id
LEFT JOIN warehouse sw ON sw.id = m.source_warehouse_id
LEFT JOIN warehouse tw ON tw.id = m.target_warehouse_id;

CREATE OR REPLACE VIEW v_request_summary AS
SELECT
    r.id,
    r.folio,
    r.status,
    r.priority,
    u.full_name AS requested_by,
    w.name AS warehouse,
    COUNT(ri.id) AS item_count,
    COALESCE(SUM(ri.quantity), 0) AS requested_units,
    COALESCE(SUM(ri.supplied_quantity), 0) AS supplied_units,
    r.required_at,
    r.created_at
FROM material_request r
JOIN app_user u ON u.id = r.requested_by
JOIN warehouse w ON w.id = r.warehouse_id
LEFT JOIN material_request_item ri ON ri.request_id = r.id
GROUP BY r.id, u.full_name, w.name;

ALTER TABLE role ENABLE ROW LEVEL SECURITY;
ALTER TABLE warehouse ENABLE ROW LEVEL SECURITY;
ALTER TABLE category ENABLE ROW LEVEL SECURITY;
ALTER TABLE supplier ENABLE ROW LEVEL SECURITY;
ALTER TABLE app_user ENABLE ROW LEVEL SECURITY;
ALTER TABLE product ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_balance ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_movement ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_movement_item ENABLE ROW LEVEL SECURITY;
ALTER TABLE material_request ENABLE ROW LEVEL SECURITY;
ALTER TABLE material_request_item ENABLE ROW LEVEL SECURITY;
ALTER TABLE incident ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;

COMMIT;
