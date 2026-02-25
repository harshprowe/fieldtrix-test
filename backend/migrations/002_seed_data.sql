-- Seed roles
INSERT INTO roles (name, level, description) VALUES 
    ('National Sales Head', 1, 'Full visibility and control across all zones'),
    ('Zonal Manager', 2, 'Manages one or more regions within a zone'),
    ('Regional Manager', 3, 'Manages multiple areas in a region'),
    ('Area Sales Manager', 4, 'Manages a set of territories in an area'),
    ('Territory Sales Officer', 5, 'Front-line sales rep covering a territory')
ON CONFLICT (name) DO NOTHING;

-- Seed organization
INSERT INTO organizations (name, slug, is_active) VALUES 
    ('Camco Sales', 'camco', true)
ON CONFLICT (slug) DO NOTHING;

-- Seed basic permissions
INSERT INTO permissions (name, description, category) VALUES
    ('schedule:view_own', 'View own schedule', 'Schedule'),
    ('appointment:book', 'Book appointments', 'Appointments'),
    ('appointment:view_own', 'View own appointments', 'Appointments'),
    ('appointment:view_team', 'View team appointments', 'Appointments'),
    ('log:record', 'Record activity logs', 'Activity Logs'),
    ('log:view_own', 'View own activity logs', 'Activity Logs'),
    ('log:view_team', 'View team activity logs', 'Activity Logs'),
    ('team:view_members', 'View team members', 'Team Management'),
    ('team:view_locations', 'Track team locations', 'Team Management'),
    ('analytics:view_team', 'View team analytics', 'Analytics'),
    ('analytics:view_region', 'View region analytics', 'Analytics'),
    ('analytics:view_zone', 'View zone analytics', 'Analytics'),
    ('report:view_team', 'View team reports', 'Reports'),
    ('report:view_region', 'View region reports', 'Reports'),
    ('report:view_zone', 'View zone reports', 'Reports'),
    ('user:create', 'Create users', 'User Management'),
    ('user:update', 'Update users', 'User Management'),
    ('user:delete', 'Delete users', 'User Management'),
    ('org:manage', 'Manage organization', 'Organization')
ON CONFLICT (name) DO NOTHING;

-- Seed role-permissions (L1 gets everything, each lower level gets appropriate permissions)
-- L1 - National Sales Head gets all
INSERT INTO role_permissions (role_id, permission_id) 
SELECT r.id, p.id FROM roles r, permissions p 
WHERE r.level = 1 
AND p.name IN ('schedule:view_own', 'appointment:book', 'appointment:view_own', 'appointment:view_team', 
               'log:record', 'log:view_own', 'log:view_team', 'team:view_members', 'team:view_locations',
               'analytics:view_team', 'analytics:view_region', 'analytics:view_zone',
               'report:view_team', 'report:view_region', 'report:view_zone',
               'user:create', 'user:update', 'user:delete', 'org:manage')
ON CONFLICT DO NOTHING;

-- L2 - Zonal Manager
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.level = 2
AND p.name IN ('schedule:view_own', 'appointment:book', 'appointment:view_own', 'appointment:view_team',
               'log:record', 'log:view_own', 'log:view_team', 'team:view_members', 'team:view_locations',
               'analytics:view_team', 'analytics:view_region', 'analytics:view_zone',
               'report:view_team', 'report:view_region', 'report:view_zone')
ON CONFLICT DO NOTHING;

-- L3 - Regional Manager
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.level = 3
AND p.name IN ('schedule:view_own', 'appointment:book', 'appointment:view_own', 'appointment:view_team',
               'log:record', 'log:view_own', 'log:view_team', 'team:view_members', 'team:view_locations',
               'analytics:view_team', 'analytics:view_region',
               'report:view_team', 'report:view_region')
ON CONFLICT DO NOTHING;

-- L4 - Area Sales Manager
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.level = 4
AND p.name IN ('schedule:view_own', 'appointment:book', 'appointment:view_own', 'appointment:view_team',
               'log:record', 'log:view_own', 'log:view_team', 'team:view_members', 'team:view_locations',
               'analytics:view_team', 'report:view_team')
ON CONFLICT DO NOTHING;

-- L5 - Territory Sales Officer (basic permissions only)
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.level = 5
AND p.name IN ('schedule:view_own', 'appointment:book', 'appointment:view_own',
               'log:record', 'log:view_own')
ON CONFLICT DO NOTHING;

SELECT 'Seeding completed successfully!' AS status;
