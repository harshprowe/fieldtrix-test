-- =============================================================================
-- Fieldtrix - Initial Schema
-- PostgreSQL multi-tenant, role-based access control
-- =============================================================================

-- ---------------------------------------------------------------------------
-- EXTENSIONS
-- ---------------------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "pg_trgm";    -- fuzzy text search later

-- ---------------------------------------------------------------------------
-- ORGANIZATIONS  (tenant root)
-- ---------------------------------------------------------------------------
CREATE TABLE organizations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(255) NOT NULL,
    slug        VARCHAR(100) UNIQUE NOT NULL,  -- url-safe identifier
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------------
-- ROLES  (hierarchy levels: 1 = highest authority)
-- ---------------------------------------------------------------------------
CREATE TABLE roles (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    level       SMALLINT NOT NULL UNIQUE,  -- 1..5, lower = more authority
    description TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Seed the five hierarchy levels
INSERT INTO roles (name, level, description) VALUES
    ('National Sales Head',         1, 'Full visibility and control across all zones'),
    ('Zonal Manager',               2, 'Manages one or more regions within a zone'),
    ('Regional Manager',            3, 'Manages multiple areas in a region'),
    ('Area Sales Manager',          4, 'Manages a set of territories in an area'),
    ('Territory Sales Officer',     5, 'Front-line sales rep covering a territory');

-- ---------------------------------------------------------------------------
-- PERMISSIONS  (named capabilities; action names drive API + UI visibility)
-- ---------------------------------------------------------------------------
CREATE TABLE permissions (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,   -- e.g. 'user:create', 'report:view_all'
    description TEXT,
    category    VARCHAR(100)                    -- grouping (e.g. 'Users', 'Reports')
);

-- ---------------------------------------------------------------------------
-- ROLE_PERMISSIONS  (which roles can perform which action)
-- ---------------------------------------------------------------------------
CREATE TABLE role_permissions (
    role_id         INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id   INTEGER NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

-- ---------------------------------------------------------------------------
-- USERS
-- ---------------------------------------------------------------------------
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id          UUID NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
    role_id         INTEGER NOT NULL REFERENCES roles(id),
    manager_id      UUID REFERENCES users(id) ON DELETE SET NULL,  -- self-ref hierarchy
    email           VARCHAR(255) NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    phone           VARCHAR(20),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Email must be unique within an organization, not globally
    UNIQUE (org_id, email)
);

CREATE INDEX idx_users_org_id   ON users(org_id);
CREATE INDEX idx_users_role_id  ON users(role_id);
CREATE INDEX idx_users_manager  ON users(manager_id);

-- ---------------------------------------------------------------------------
-- REFRESH_TOKENS  (server-side tracking for revocation)
-- ---------------------------------------------------------------------------
CREATE TABLE refresh_tokens (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash  VARCHAR(255) NOT NULL UNIQUE,  -- SHA-256 of the raw JWT
    issued_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at  TIMESTAMPTZ NOT NULL,
    revoked     BOOLEAN NOT NULL DEFAULT FALSE,
    revoked_at  TIMESTAMPTZ,
    ip_address  INET,
    user_agent  TEXT
);

CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);

-- ---------------------------------------------------------------------------
-- AUDIT_LOGS  (CUD transaction log — no SELECT logging)
-- ---------------------------------------------------------------------------
CREATE TABLE audit_logs (
    id          BIGSERIAL PRIMARY KEY,
    org_id      UUID NOT NULL,                  -- denormalised for fast org-scoped queries
    user_id     UUID,                           -- NULL if action by system
    action      VARCHAR(10) NOT NULL            -- 'CREATE' | 'UPDATE' | 'DELETE'
                CHECK (action IN ('CREATE', 'UPDATE', 'DELETE')),
    entity_type VARCHAR(100) NOT NULL,          -- table / domain object name
    entity_id   TEXT NOT NULL,                  -- PK of affected row (cast to text)
    old_data    JSONB,                          -- previous state (NULL on CREATE)
    new_data    JSONB,                          -- new state     (NULL on DELETE)
    ip_address  INET,
    user_agent  TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_org         ON audit_logs(org_id);
CREATE INDEX idx_audit_user        ON audit_logs(user_id);
CREATE INDEX idx_audit_entity      ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_created_at  ON audit_logs(created_at DESC);

-- ---------------------------------------------------------------------------
-- ROW-LEVEL SECURITY  (defense-in-depth: enforce org_id isolation at DB layer)
-- Requires the application to SET LOCAL app.current_org_id = '...' per connection.
-- ---------------------------------------------------------------------------

ALTER TABLE users       ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs  ENABLE ROW LEVEL SECURITY;

-- Policy: users can only see rows belonging to their organisation
CREATE POLICY org_isolation_users ON users
    USING (org_id = current_setting('app.current_org_id', TRUE)::UUID);

CREATE POLICY org_isolation_audit ON audit_logs
    USING (org_id = current_setting('app.current_org_id', TRUE)::UUID);

-- Superuser / migration role bypasses RLS
-- Application uses a restricted role (see .env.example)

-- ---------------------------------------------------------------------------
-- AUTO-UPDATE updated_at TRIGGER
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_organizations_updated_at
    BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ---------------------------------------------------------------------------
-- FEATURE MODELS: Appointments, Activity Logs, Locations, Performance Metrics, Reports
-- ---------------------------------------------------------------------------

-- APPOINTMENTS: Scheduled meetings/calls for sales reps
CREATE TABLE appointments (
    id                  SERIAL PRIMARY KEY,
    org_id              UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_by_id       UUID NOT NULL REFERENCES users(id),
    
    title               VARCHAR(255) NOT NULL,
    description         TEXT,
    scheduled_date      DATE NOT NULL,
    scheduled_time      TIME NOT NULL,
    duration_minutes    INTEGER DEFAULT 30,
    location            VARCHAR(255),
    contact_name        VARCHAR(255),
    contact_phone       VARCHAR(20),
    contact_email       VARCHAR(255),
    
    status              VARCHAR(50) DEFAULT 'scheduled' NOT NULL,  -- scheduled, completed, cancelled, rescheduled
    notes               TEXT,
    outcome             VARCHAR(255),
    
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_appointments_user_org   ON appointments(user_id, org_id);
CREATE INDEX idx_appointments_date       ON appointments(scheduled_date);
CREATE INDEX idx_appointments_status     ON appointments(status);

CREATE TRIGGER trg_appointments_updated_at
    BEFORE UPDATE ON appointments
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ACTIVITY_LOGS: Recorded field activities (calls, visits, proposals, orders)
CREATE TABLE activity_logs (
    id                  SERIAL PRIMARY KEY,
    org_id              UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    activity_type       VARCHAR(50) NOT NULL,  -- call, visit, proposal, order, follow_up, email, other
    title               VARCHAR(255) NOT NULL,
    description         TEXT,
    logged_date         DATE NOT NULL,
    duration_minutes    INTEGER DEFAULT 0,
    
    customer_name       VARCHAR(255),
    customer_phone      VARCHAR(20),
    customer_email      VARCHAR(255),
    
    outcome             VARCHAR(255),
    amount              FLOAT,
    
    custom_metadata     JSONB DEFAULT '{}',
    
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_activity_logs_user_org  ON activity_logs(user_id, org_id);
CREATE INDEX idx_activity_logs_date      ON activity_logs(logged_date);
CREATE INDEX idx_activity_logs_type      ON activity_logs(activity_type);

CREATE TRIGGER trg_activity_logs_updated_at
    BEFORE UPDATE ON activity_logs
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- LOCATIONS: GPS tracking for field team members
CREATE TABLE locations (
    id                  SERIAL PRIMARY KEY,
    org_id              UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    latitude            FLOAT NOT NULL,
    longitude           FLOAT NOT NULL,
    accuracy            FLOAT,
    
    address             VARCHAR(500),
    
    timestamp           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_locations_user_org     ON locations(user_id, org_id);
CREATE INDEX idx_locations_timestamp    ON locations(timestamp);

-- PERFORMANCE_METRICS: Aggregated daily/weekly KPIs for analytics
CREATE TABLE performance_metrics (
    id                  SERIAL PRIMARY KEY,
    org_id              UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    metric_date         DATE NOT NULL,
    period              VARCHAR(20) DEFAULT 'daily',  -- daily, weekly, monthly
    
    metric_type         VARCHAR(50) NOT NULL,  -- calls_made, visits, proposals, orders, revenue, conversion_rate, avg_deal_size, etc
    value               FLOAT NOT NULL,
    target              FLOAT,
    
    breakdown           JSONB DEFAULT '{}',  -- e.g. {calls_by_type: {new: 5, follow_up: 3}}
    
    calculated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_metrics_user_org_period ON performance_metrics(user_id, org_id, metric_date);
CREATE INDEX idx_metrics_metric_type      ON performance_metrics(metric_type);

-- REPORTS: Generated daily/weekly snapshots for teams, regions, zones
CREATE TABLE reports (
    id                  SERIAL PRIMARY KEY,
    org_id              UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    
    report_type         VARCHAR(50) NOT NULL,  -- team_daily, team_weekly, region_daily, zone_daily, etc
    level               SMALLINT,  -- 2=Zone, 3=Region, 4=Area, 5=Rep
    scope_id            UUID REFERENCES users(id),  -- Manager for whom report is generated
    
    report_date         DATE NOT NULL,
    period_start        DATE,
    period_end          DATE,
    
    total_calls         INTEGER DEFAULT 0,
    total_visits        INTEGER DEFAULT 0,
    total_proposals     INTEGER DEFAULT 0,
    total_orders        INTEGER DEFAULT 0,
    total_revenue       FLOAT DEFAULT 0,
    
    summary             JSONB DEFAULT '{}',
    team_performance    JSONB DEFAULT '{}',  -- top/bottom performers
    
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reports_org_date       ON reports(org_id, report_date);
CREATE INDEX idx_reports_level          ON reports(level);
