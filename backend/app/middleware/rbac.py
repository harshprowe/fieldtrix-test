"""
Role-Based Access Control decorators & organization isolation.

Usage in routes:
    @require_active_user                         # any authenticated, active user
    @require_permission("user:create")           # role must have this permission
    @require_level(max_level=3)                  # level 1, 2, 3 can access (RM and above)
    @require_org_access                          # validates org_id from JWT matches resource
    
Organization Isolation:
    - All users scoped to their org_id from JWT claims
    - Cross-org resource access is blocked with 403
    - Schema-per-tenant: Each org has separate PostgreSQL schema
    - Automatic schema switching based on JWT org_id
"""
from functools import wraps
from flask import jsonify, request, g
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models.user import User
from app.utils.schema_context import set_search_path, get_schema_name


# ------------------------------------------------------------------ helpers

def _current_user() -> User | None:
    """
    Get current user from JWT identity.
    Always queries public.users to avoid schema issues during authentication.
    """
    from sqlalchemy import text
    user_id = get_jwt_identity()
    
    # Query public.users explicitly to get user with org_id
    result = db.session.execute(text("""
        SELECT id, email, first_name, last_name, role_id, org_id, is_active
        FROM public.users
        WHERE id = :user_id
    """), {"user_id": user_id}).fetchone()
    
    if not result:
        return None
    
    # Create a minimal user object for permission checks
    # This avoids SQLAlchemy trying to load org_id from schema tables
    class SimpleUser:
        def __init__(self, row):
            self.id = row[0]
            self.email = row[1]
            self.first_name = row[2]
            self.last_name = row[3]
            self.role_id = row[4]
            self.org_id = row[5]
            self.is_active = row[6]
            self._role = None
            self._org = None
        
        @property
        def role(self):
            if not self._role:
                from app.models.role import Role
                self._role = db.session.get(Role, self.role_id)
            return self._role
        
        @property
        def organization(self):
            if not self._org:
                from app.models.organization import Organization
                self._org = db.session.get(Organization, self.org_id)
            return self._org
        
        @property
        def role_level(self):
            return self.role.level if self.role else 99
        
        def has_permission(self, permission_name: str) -> bool:
            if not self.role:
                return False
            return any(p.name == permission_name for p in self.role.permissions)
    
    return SimpleUser(result)


def _forbidden(msg="You do not have permission to perform this action."):
    return jsonify({"ok": False, "message": msg}), 403


def _unauthorized(msg="Authentication required."):
    return jsonify({"ok": False, "message": msg}), 401


def _get_org_id_from_jwt() -> str | None:
    """Extract and validate the org_id from JWT claims."""
    try:
        return get_jwt().get("org_id")
    except Exception:
        return None


def get_current_user():
    """
    Public function to get the current authenticated user.
    Used by route handlers that need access to user info.
    """
    return _current_user()


def _get_request_org_id() -> str | None:
    """Extract org_id from request body if present."""
    body = request.get_json(silent=True) or {}
    return body.get("org_id")


# ------------------------------------------------------------------ decorators

def require_active_user(fn):
    """
    Ensures the JWT is valid and the user account is active.
    Also sets the PostgreSQL search_path to the user's organization schema.
    Use this as the base guard on all protected routes.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            return _unauthorized()

        user = _current_user()
        if not user or not user.is_active:
            return _unauthorized("Account inactive or not found.")

        # Set schema context based on user's organization
        claims = get_jwt()
        org_id = claims.get("org_id")
        if org_id:
            # Get organization to find schema_name
            from app.models.organization import Organization
            org = db.session.get(Organization, org_id)
            if org and org.schema_name:
                set_search_path(org.schema_name)
                g.current_org = org
        
        return fn(*args, **kwargs)
    return wrapper


def require_permission(permission_name: str):
    """
    Allows access only if the authenticated user's role has the named permission.
    The frontend should also hide UI elements using the /auth/me permissions list.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception:
                return _unauthorized()

            user = _current_user()
            if not user or not user.is_active:
                return _unauthorized("Account inactive or not found.")

            if not user.has_permission(permission_name):
                return _forbidden(f"Permission '{permission_name}' required.")

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def require_level(max_level: int):
    """
    Allows access only to roles whose level <= max_level.
    E.g. require_level(3) → National Sales Head (1), Zonal Manager (2),
                              Regional Manager (3) can access.
    Territory Sales Officer (5) cannot.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception:
                return _unauthorized()

            claims = get_jwt()
            role_level = claims.get("role_level", 99)

            if role_level > max_level:
                return _forbidden(f"This action requires at least level-{max_level} authority.")

            user = _current_user()
            if not user or not user.is_active:
                return _unauthorized("Account inactive or not found.")

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def same_org_required(fn):
    """
    Injects the authenticated user's org_id and enforces that any 'org_id'
    in the request body cannot be different from the JWT org_id.
    Prevents horizontal privilege escalation.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            return _unauthorized()
        
        jwt_org_id = _get_org_id_from_jwt()
        request_org_id = _get_request_org_id()
        
        # If request includes org_id, it must match JWT org_id
        if request_org_id and request_org_id != jwt_org_id:
            return _forbidden("You can only perform actions within your organization.")
        
        return fn(*args, **kwargs)
    return wrapper


def require_org_access(required_org_id_param: str = "org_id"):
    """
    Enforces that the authenticated user is accessing resources from their own organization.
    
    Args:
        required_org_id_param: Name of the parameter in function args that contains org_id to check
    
    Example:
        @require_org_access("org_id")
        def get_org_data(org_id):
            ...
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception:
                return _unauthorized()
            
            jwt_org_id = _get_org_id_from_jwt()
            if not jwt_org_id:
                return _unauthorized("Organization context missing from token.")
            
            # Get the org_id being accessed from kwargs (or args if positional)
            requested_org_id = kwargs.get(required_org_id_param)
            if not requested_org_id and len(args) > 0:
                # Try to get from positional args (after self if it's a method)
                requested_org_id = args[0] if args else None
            
            # If we have a specific org_id to check, verify it matches
            if requested_org_id and str(requested_org_id) != str(jwt_org_id):
                return _forbidden("You can only access resources from your organization.")
            
            return fn(*args, **kwargs)
        return wrapper
    return decorator
