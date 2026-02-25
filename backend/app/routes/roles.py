"""
Roles & permissions — read-only for most; seeding via CLI command.
"""
from flask import Blueprint
from app.models.role import Role
from app.middleware.rbac import require_active_user
from app.utils.responses import success

roles_bp = Blueprint("roles", __name__, url_prefix="/roles")


@roles_bp.get("/")
@require_active_user
def list_roles():
    """Return all roles. Frontend uses this to build dropdowns."""
    roles = Role.query.order_by(Role.level).all()
    return success(data=[r.to_dict() for r in roles])
