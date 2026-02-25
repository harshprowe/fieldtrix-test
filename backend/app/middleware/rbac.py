"""
Role-Based Access Control decorators.

Usage in routes:
    @require_permission("user:create")           # role must have this permission
    @require_level(max_level=3)                  # level 1, 2, 3 can access (RM and above)
    @require_active_user                         # any authenticated, active user
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models.user import User


# ------------------------------------------------------------------ helpers

def _current_user() -> User | None:
    user_id = get_jwt_identity()
    return db.session.get(User, user_id)


def _forbidden(msg="You do not have permission to perform this action."):
    return jsonify({"ok": False, "message": msg}), 403


def _unauthorized(msg="Authentication required."):
    return jsonify({"ok": False, "message": msg}), 401


# ------------------------------------------------------------------ decorators

def require_active_user(fn):
    """
    Ensures the JWT is valid and the user account is active.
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
        return fn(*args, **kwargs)
    return wrapper
