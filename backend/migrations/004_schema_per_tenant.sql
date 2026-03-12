-- Migration: Schema-per-tenant architecture
-- Each organization gets its own PostgreSQL schema for complete data isolation

-- Create schemas for each pharmaceutical organization
CREATE SCHEMA IF NOT EXISTS cipla;
CREATE SCHEMA IF NOT EXISTS zydus;
CREATE SCHEMA IF NOT EXISTS sun;
CREATE SCHEMA IF NOT EXISTS lupin;
CREATE SCHEMA IF NOT EXISTS drrl;
CREATE SCHEMA IF NOT EXISTS aurobindo;
CREATE SCHEMA IF NOT EXISTS cadila;
CREATE SCHEMA IF NOT EXISTS intas;

-- Grant usage on schemas
GRANT USAGE ON SCHEMA cipla TO CURRENT_USER;
GRANT USAGE ON SCHEMA zydus TO CURRENT_USER;
GRANT USAGE ON SCHEMA sun TO CURRENT_USER;
GRANT USAGE ON SCHEMA lupin TO CURRENT_USER;
GRANT USAGE ON SCHEMA drrl TO CURRENT_USER;
GRANT USAGE ON SCHEMA aurobindo TO CURRENT_USER;
GRANT USAGE ON SCHEMA cadila TO CURRENT_USER;
GRANT USAGE ON SCHEMA intas TO CURRENT_USER;

-- Grant all privileges on schema tables
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA cipla TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA zydus TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA sun TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA lupin TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA drrl TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA aurobindo TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA cadila TO CURRENT_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA intas TO CURRENT_USER;

-- Function to create tenant-specific tables in a schema
CREATE OR REPLACE FUNCTION create_tenant_tables(schema_name TEXT, org_id UUID)
RETURNS VOID AS $$
BEGIN
    -- Set search path to target schema
    EXECUTE format('SET search_path TO %I, public', schema_name);
    
    -- Create users table (org-specific, no org_id needed)
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.users (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            first_name VARCHAR(100),
            last_name VARCHAR(100),
            phone VARCHAR(20),
            role_id UUID REFERENCES public.roles(id) ON DELETE SET NULL,
            manager_id UUID REFERENCES %I.users(id) ON DELETE SET NULL,
            is_active BOOLEAN DEFAULT TRUE,
            last_login TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name);
    
    -- Create indexes on users
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_users_email ON %I.users(email)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_users_role ON %I.users(role_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_users_manager ON %I.users(manager_id)', schema_name, schema_name);
    
    -- Create refresh_tokens table
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.refresh_tokens (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            token VARCHAR(500) UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            revoked BOOLEAN DEFAULT FALSE
        )', schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_refresh_tokens_user ON %I.refresh_tokens(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_refresh_tokens_token ON %I.refresh_tokens(token)', schema_name, schema_name);
    
    -- Create appointments table
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.appointments (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            client_name VARCHAR(255) NOT NULL,
            client_contact VARCHAR(100),
            appointment_date TIMESTAMP NOT NULL,
            location VARCHAR(255),
            notes TEXT,
            status VARCHAR(50) DEFAULT ''scheduled'',
            created_by_id UUID REFERENCES %I.users(id),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_appointments_user ON %I.appointments(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_appointments_date ON %I.appointments(appointment_date)', schema_name, schema_name);
    
    -- Create activity_logs table
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.activity_logs (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            activity_type VARCHAR(50) NOT NULL,
            client_name VARCHAR(255),
            notes TEXT,
            location VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_activity_logs_user ON %I.activity_logs(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_activity_logs_type ON %I.activity_logs(activity_type)', schema_name, schema_name);
    
    -- Create locations table (GPS tracking)
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.locations (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            latitude DECIMAL(10, 8) NOT NULL,
            longitude DECIMAL(11, 8) NOT NULL,
            accuracy DECIMAL(10, 2),
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_locations_user ON %I.locations(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_locations_time ON %I.locations(recorded_at)', schema_name, schema_name);
    
    -- Create performance_metrics table
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.performance_metrics (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            metric_type VARCHAR(100) NOT NULL,
            value DECIMAL(15, 2) NOT NULL,
            period_start DATE NOT NULL,
            period_end DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_performance_user ON %I.performance_metrics(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_performance_type ON %I.performance_metrics(metric_type)', schema_name, schema_name);
    
    -- Create reports table
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS %I.reports (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES %I.users(id) ON DELETE CASCADE,
            report_type VARCHAR(100) NOT NULL,
            title VARCHAR(255) NOT NULL,
            content TEXT,
            file_path VARCHAR(500),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )', schema_name, schema_name);
    
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_reports_user ON %I.reports(user_id)', schema_name, schema_name);
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_reports_type ON %I.reports(report_type)', schema_name, schema_name);
    
    -- Store schema mapping in public.organizations
    EXECUTE format('UPDATE public.organizations SET schema_name = %L WHERE id = %L', schema_name, org_id);
    
    -- Reset search path
    SET search_path TO public;
END;
$$ LANGUAGE plpgsql;

-- Add schema_name column to organizations table
ALTER TABLE public.organizations ADD COLUMN IF NOT EXISTS schema_name VARCHAR(100);

-- Create tables for each organization
DO $$
DECLARE
    org RECORD;
BEGIN
    FOR org IN 
        SELECT id, slug FROM public.organizations 
        WHERE slug IN ('cipla', 'zydus', 'sun-pharma', 'lupin', 'drrl', 'aurobindo', 'cadila', 'intas')
    LOOP
        -- Map slug to schema name (handle sun-pharma special case)
        CASE org.slug
            WHEN 'sun-pharma' THEN
                PERFORM create_tenant_tables('sun', org.id);
            ELSE
                PERFORM create_tenant_tables(org.slug, org.id);
        END CASE;
    END LOOP;
END $$;

-- Grant privileges on future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA cipla GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA zydus GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA sun GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA lupin GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA drrl GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA aurobindo GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA cadila GRANT ALL ON TABLES TO CURRENT_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA intas GRANT ALL ON TABLES TO CURRENT_USER;
