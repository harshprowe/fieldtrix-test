-- =============================================================================
-- Pharmaceutical Organizations & Sample Data
-- Multiple organizations for data isolation testing
-- =============================================================================

-- Insert additional pharmaceutical organizations
INSERT INTO organizations (name, slug, is_active) VALUES 
    ('Cipla Limited', 'cipla', true),
    ('Zydus Pharmaceuticals', 'zydus', true),
    ('Sun Pharmaceutical', 'sun-pharma', true),
    ('Lupin Pharmaceuticals', 'lupin', true),
    ('Dr. Reddy''s Laboratories', 'drrl', true),
    ('Aurobindo Pharma', 'aurobindo', true),
    ('Cadila Healthcare', 'cadila', true),
    ('Intas Pharmaceuticals', 'intas', true)
ON CONFLICT (slug) DO NOTHING;

-- Get organization IDs (we'll need these for user creation)
-- Note: Use INSERT ... ON CONFLICT to handle potentially existing orgs

-- =============================================================================
-- CIPLA Sample Users (Role hierarchy: 1=NSH, 2=ZM, 3=RM, 4=ASM, 5=TSO)
-- =============================================================================
-- Get Cipla org_id
WITH cipla_org AS (
    SELECT id FROM organizations WHERE slug = 'cipla'
)
INSERT INTO users (org_id, role_id, email, password_hash, first_name, last_name, phone, is_active)
SELECT 
    cipla_org.id,
    roles.id,
    CASE 
        WHEN roles.level = 1 THEN 'nsh.cipla@pharma.com'
        WHEN roles.level = 2 THEN 'zm.cipla@pharma.com'
        WHEN roles.level = 3 THEN 'rm.cipla@pharma.com'
        WHEN roles.level = 4 THEN 'asm.cipla@pharma.com'
        WHEN roles.level = 5 THEN 'tso.cipla@pharma.com'
    END as email,
    '$2b$12$X9KmKzqLbVhG8KzYPwYc.eEv5qpZKvzKfjqjt0j.7m9RW/.Cjl6u6',  -- bcrypted 'password123'
    CASE 
        WHEN roles.level = 1 THEN 'Rajesh'
        WHEN roles.level = 2 THEN 'Priya'
        WHEN roles.level = 3 THEN 'Amit'
        WHEN roles.level = 4 THEN 'Sneha'
        WHEN roles.level = 5 THEN 'Vikram'
    END as first_name,
    CASE 
        WHEN roles.level = 1 THEN 'Sharma'
        WHEN roles.level = 2 THEN 'Kumar'
        WHEN roles.level = 3 THEN 'Patel'
        WHEN roles.level = 4 THEN 'Singh'
        WHEN roles.level = 5 THEN 'Verma'
    END as last_name,
    '+91' || LPAD((RANDOM() * 9000000000)::bigint::text, 10, '0') as phone,
    true
FROM cipla_org, roles
WHERE roles.level <= 3
ON CONFLICT (org_id, email) DO NOTHING;

-- =============================================================================
-- ZYDUS Sample Users
-- =============================================================================
WITH zydus_org AS (
    SELECT id FROM organizations WHERE slug = 'zydus'
)
INSERT INTO users (org_id, role_id, email, password_hash, first_name, last_name, phone, is_active)
SELECT 
    zydus_org.id,
    roles.id,
    CASE 
        WHEN roles.level = 1 THEN 'nsh.zydus@pharma.com'
        WHEN roles.level = 2 THEN 'zm.zydus@pharma.com'
        WHEN roles.level = 3 THEN 'rm.zydus@pharma.com'
        WHEN roles.level = 4 THEN 'asm.zydus@pharma.com'
        WHEN roles.level = 5 THEN 'tso.zydus@pharma.com'
    END as email,
    '$2b$12$X9KmKzqLbVhG8KzYPwYc.eEv5qpZKvzKfjqjt0j.7m9RW/.Cjl6u6',
    CASE 
        WHEN roles.level = 1 THEN 'Anand'
        WHEN roles.level = 2 THEN 'Meera'
        WHEN roles.level = 3 THEN 'Rohan'
        WHEN roles.level = 4 THEN 'Divya'
        WHEN roles.level = 5 THEN 'Arjun'
    END as first_name,
    CASE 
        WHEN roles.level = 1 THEN 'Desai'
        WHEN roles.level = 2 THEN 'Joshi'
        WHEN roles.level = 3 THEN 'Reddy'
        WHEN roles.level = 4 THEN 'Gupta'
        WHEN roles.level = 5 THEN 'Iyer'
    END as last_name,
    '+91' || LPAD((RANDOM() * 9000000000)::bigint::text, 10, '0') as phone,
    true
FROM zydus_org, roles
WHERE roles.level <= 3
ON CONFLICT (org_id, email) DO NOTHING;

-- =============================================================================
-- SUN PHARMA Sample Users
-- =============================================================================
WITH sun_org AS (
    SELECT id FROM organizations WHERE slug = 'sun-pharma'
)
INSERT INTO users (org_id, role_id, email, password_hash, first_name, last_name, phone, is_active)
SELECT 
    sun_org.id,
    roles.id,
    CASE 
        WHEN roles.level = 1 THEN 'nsh.sun@pharma.com'
        WHEN roles.level = 2 THEN 'zm.sun@pharma.com'
        WHEN roles.level = 3 THEN 'rm.sun@pharma.com'
        WHEN roles.level = 4 THEN 'asm.sun@pharma.com'
        WHEN roles.level = 5 THEN 'tso.sun@pharma.com'
    END as email,
    '$2b$12$X9KmKzqLbVhG8KzYPwYc.eEv5qpZKvzKfjqjt0j.7m9RW/.Cjl6u6',
    CASE 
        WHEN roles.level = 1 THEN 'Sunil'
        WHEN roles.level = 2 THEN 'Geeta'
        WHEN roles.level = 3 THEN 'Rahul'
        WHEN roles.level = 4 THEN 'Neha'
        WHEN roles.level = 5 THEN 'Arun'
    END as first_name,
    CASE 
        WHEN roles.level = 1 THEN 'Chopra'
        WHEN roles.level = 2 THEN 'Malhotra'
        WHEN roles.level = 3 THEN 'Saxena'
        WHEN roles.level = 4 THEN 'Nair'
        WHEN roles.level = 5 THEN 'Rao'
    END as last_name,
    '+91' || LPAD((RANDOM() * 9000000000)::bigint::text, 10, '0') as phone,
    true
FROM sun_org, roles
WHERE roles.level <= 3
ON CONFLICT (org_id, email) DO NOTHING;

-- =============================================================================
-- LUPIN Sample Users
-- =============================================================================
WITH lupin_org AS (
    SELECT id FROM organizations WHERE slug = 'lupin'
)
INSERT INTO users (org_id, role_id, email, password_hash, first_name, last_name, phone, is_active)
SELECT 
    lupin_org.id,
    roles.id,
    CASE 
        WHEN roles.level = 1 THEN 'nsh.lupin@pharma.com'
        WHEN roles.level = 2 THEN 'zm.lupin@pharma.com'
        WHEN roles.level = 3 THEN 'rm.lupin@pharma.com'
        WHEN roles.level = 4 THEN 'asm.lupin@pharma.com'
        WHEN roles.level = 5 THEN 'tso.lupin@pharma.com'
    END as email,
    '$2b$12$X9KmKzqLbVhG8KzYPwYc.eEv5qpZKvzKfjqjt0j.7m9RW/.Cjl6u6',
    CASE 
        WHEN roles.level = 1 THEN 'Vikram'
        WHEN roles.level = 2 THEN 'Anjali'
        WHEN roles.level = 3 THEN 'Manish'
        WHEN roles.level = 4 THEN 'Isha'
        WHEN roles.level = 5 THEN 'Karan'
    END as first_name,
    CASE 
        WHEN roles.level = 1 THEN 'Pandey'
        WHEN roles.level = 2 THEN 'Kumar'
        WHEN roles.level = 3 THEN 'Verma'
        WHEN roles.level = 4 THEN 'Dey'
        WHEN roles.level = 5 THEN 'Agarwal'
    END as last_name,
    '+91' || LPAD((RANDOM() * 9000000000)::bigint::text, 10, '0') as phone,
    true
FROM lupin_org, roles
WHERE roles.level <= 3
ON CONFLICT (org_id, email) DO NOTHING;

-- =============================================================================
-- Data Integrity Constraints: Ensure each org's data is isolated
-- RLS policies were already created in 001_initial_schema.sql
-- This just verifies the setup
-- =============================================================================

SELECT 'Pharmaceutical organizations seeded successfully!' AS status;
SELECT COUNT(*) as total_orgs FROM organizations;
SELECT COUNT(*) as total_users FROM users;
