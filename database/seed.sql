INSERT INTO warehouse (code, name, address) VALUES
    ('CEN', 'Central', 'Zona industrial central'),
    ('NOR', 'Norte', 'Parque industrial norte'),
    ('SUR', 'Sur', 'Corredor logístico sur')
ON CONFLICT (code) DO NOTHING;

INSERT INTO category (name) VALUES
    ('Herramientas'),
    ('Seguridad'),
    ('Materiales'),
    ('Eléctrico')
ON CONFLICT (name) DO NOTHING;

INSERT INTO app_user (role_id, full_name, email, password_hash)
SELECT r.id, seed.full_name, seed.email, crypt(seed.password, gen_salt('bf', 12))
FROM (
    VALUES
        ('Administrador', 'Lucía Herrera', 'admin@almacen.com', 'Admin123!'),
        ('Trabajador', 'Diego Santos', 'operador@almacen.com', 'Operador123!'),
        ('Cliente', 'Sofía Moreno', 'cliente@almacen.com', 'Cliente123!')
) AS seed(role_name, full_name, email, password)
JOIN role AS r ON r.name = seed.role_name
ON CONFLICT (email) DO NOTHING;
