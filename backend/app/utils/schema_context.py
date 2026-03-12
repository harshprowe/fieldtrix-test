"""
Schema Context Management for Multi-Tenant Architecture
Provides utilities for switching between organization schemas
"""
from functools import wraps
from flask import g
from app.extensions import db

# Schema name mapping (slug -> schema)
SCHEMA_MAP = {
    'cipla': 'cipla',
    'zydus': 'zydus',
    'sun-pharma': 'sun',
    'lupin': 'lupin',
    'drrl': 'drrl',
    'aurobindo': 'aurobindo',
    'cadila': 'cadila',
    'intas': 'intas'
}


def get_schema_name(org_slug):
    """Get PostgreSQL schema name from organization slug"""
    return SCHEMA_MAP.get(org_slug, 'public')


def set_search_path(schema_name):
    """
    Set PostgreSQL search_path for the current session
    This ensures all queries use the correct organization schema
    """
    try:
        # Validate schema name to prevent SQL injection
        if schema_name not in SCHEMA_MAP.values() and schema_name != 'public':
            raise ValueError(f"Invalid schema name: {schema_name}")
        
        # Set search path with fallback to public for shared tables
        db.session.execute(db.text(f"SET search_path TO {schema_name}, public"))
        db.session.commit()
        
        # Store current schema in Flask's g context
        g.current_schema = schema_name
        
        return True
    except Exception as e:
        print(f"Error setting search path: {e}")
        db.session.rollback()
        return False


def get_current_schema():
    """Get the current schema from Flask's g context"""
    return getattr(g, 'current_schema', 'public')


def reset_search_path():
    """Reset search path to public (default)"""
    try:
        db.session.execute(db.text("SET search_path TO public"))
        db.session.commit()
        g.current_schema = 'public'
        return True
    except Exception as e:
        print(f"Error resetting search path: {e}")
        db.session.rollback()
        return False


def with_schema(schema_name):
    """
    Decorator to execute a function within a specific schema context
    
    Usage:
        @with_schema('cipla')
        def get_cipla_users():
            return User.query.all()
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            previous_schema = get_current_schema()
            try:
                set_search_path(schema_name)
                result = func(*args, **kwargs)
                return result
            finally:
                # Restore previous schema
                if previous_schema != schema_name:
                    set_search_path(previous_schema)
        return wrapper
    return decorator


def get_org_schema_from_token():
    """
    Extract organization schema from JWT token stored in g.user
    Returns schema name or 'public' if not found
    """
    from flask import g
    
    if hasattr(g, 'user') and g.user:
        org_id = g.user.get('org_id')
        if org_id:
            # Query organization to get schema_name
            from app.models.organization import Organization
            with db.session.begin_nested():
                org = db.session.query(Organization).filter_by(id=org_id).first()
                if org and org.schema_name:
                    return org.schema_name
    
    return 'public'


def ensure_org_schema(func):
    """
    Decorator to automatically set schema based on authenticated user's organization
    Use this on API routes that need to query org-specific data
    
    Usage:
        @app.route('/api/v1/users')
        @jwt_required()
        @ensure_org_schema
        def get_users():
            return User.query.all()  # Automatically queries from correct schema
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Get schema from authenticated user's org
        schema = get_org_schema_from_token()
        
        # Set search path
        set_search_path(schema)
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            # Clean up
            db.session.close()
    
    return wrapper


def create_tenant_schema(org_slug, org_id):
    """
    Create a new schema for an organization
    Used when onboarding new organizations
    """
    schema_name = get_schema_name(org_slug)
    
    try:
        # Create schema
        db.session.execute(db.text(f"CREATE SCHEMA IF NOT EXISTS {schema_name}"))
        
        # Grant privileges
        db.session.execute(db.text(f"GRANT USAGE ON SCHEMA {schema_name} TO CURRENT_USER"))
        db.session.execute(db.text(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA {schema_name} TO CURRENT_USER"))
        
        # Create tables using the stored procedure
        db.session.execute(
            db.text("SELECT create_tenant_tables(:schema, :org_id)"),
            {"schema": schema_name, "org_id": org_id}
        )
        
        db.session.commit()
        
        print(f"✅ Created schema '{schema_name}' for organization {org_slug}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating schema for {org_slug}: {e}")
        db.session.rollback()
        return False
