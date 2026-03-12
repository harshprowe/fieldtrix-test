"""
User management routes.
All routes are org-scoped: a user can never see or act on data from another org.
Organization isolation is enforced via JWT claims and database layer validation.
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt, get_jwt_identity

from app.extensions import db, bcrypt
from app.models.user import User
from app.models.role import Role
from app.middleware.rbac import require_active_user, require_permission, require_level, same_org_required
from app.utils.responses import success, error
from app.utils.audit import log_action

users_bp = Blueprint("users", __name__, url_prefix="/users")


def _org_id() -> str:
    """Extract org_id from the JWT — never trust a client-supplied value."""
    return get_jwt().get("org_id")


def _caller_level() -> int:
    return get_jwt().get("role_level", 99)


# ---------------------------------------------------------------------------
# GET /users  — list users in the same org (filtered by caller's visible range)
# ---------------------------------------------------------------------------
@users_bp.get("/")
@require_active_user
def list_users():
    org_id  = _org_id()
    caller_level = _caller_level()

    # Each user can see themselves + those they manage (higher level number)
    query   = User.query.filter_by(org_id=org_id)

    # Only level-1 (NSH) sees everyone; others see subordinates only
    if caller_level > 1:
        query = query.join(Role).filter(Role.level >= caller_level)

    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    paged    = query.paginate(page=page, per_page=per_page, error_out=False)

    return success(data={
        "users": [u.to_dict() for u in paged.items],
        "total": paged.total,
        "page":  paged.page,
        "pages": paged.pages,
    })


# ---------------------------------------------------------------------------
# GET /users/<user_id>
# ---------------------------------------------------------------------------
@users_bp.get("/<uuid:user_id>")
@require_active_user
def get_user(user_id):
    org_id  = _org_id()
    user    = User.query.filter_by(id=user_id, org_id=org_id).first()
    if not user:
        return error("User not found.", 404)
    return success(data=user.to_dict())


# ---------------------------------------------------------------------------
# POST /users  — create a new user  (requires 'user:create' permission)
# ---------------------------------------------------------------------------
@users_bp.post("/")
@require_permission("user:create")
@same_org_required
def create_user():
    org_id       = _org_id()
    caller_level = _caller_level()
    body         = request.get_json(silent=True) or {}

    required = ("email", "password", "first_name", "last_name", "role_id")
    missing  = [f for f in required if not body.get(f)]
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", 400)

    role = db.session.get(Role, body["role_id"])
    if not role:
        return error("Invalid role_id.", 400)

    # Callers can only create users at a lower authority level
    if role.level <= caller_level:
        return error("You cannot create a user with equal or higher authority.", 403)

    email = body["email"].strip().lower()
    if User.query.filter_by(org_id=org_id, email=email).first():
        return error("A user with this email already exists in the organisation.", 409)

    user = User(
        org_id        = org_id,
        role_id       = body["role_id"],
        email         = email,
        password_hash = bcrypt.generate_password_hash(body["password"]).decode(),
        first_name    = body["first_name"].strip(),
        last_name     = body["last_name"].strip(),
        phone         = body.get("phone", "").strip() or None,
        manager_id    = body.get("manager_id"),
    )
    db.session.add(user)
    log_action("CREATE", "User", "pending", new_data={"email": email, "role_id": body["role_id"]})
    db.session.flush()  # get user.id
    user_id = str(user.id)
    # Update audit entity_id now that we have it
    db.session.commit()
    return success(data=user.to_dict(), message="User created successfully.", status=201)


# ---------------------------------------------------------------------------
# PATCH /users/<user_id>
# ---------------------------------------------------------------------------
@users_bp.patch("/<uuid:user_id>")
@require_permission("user:edit")
@same_org_required
def update_user(user_id):
    org_id       = _org_id()
    caller_level = _caller_level()
    caller_id    = get_jwt_identity()

    user = User.query.filter_by(id=user_id, org_id=org_id).first()
    if not user:
        return error("User not found.", 404)

    # Only edit subordinates (or yourself for profile fields)
    if str(user.id) != caller_id and user.role_level <= caller_level:
        return error("You can only edit users with lower authority.", 403)

    body     = request.get_json(silent=True) or {}
    old_data = user.to_dict()

    if "first_name" in body:
        user.first_name = body["first_name"].strip()
    if "last_name" in body:
        user.last_name = body["last_name"].strip()
    if "phone" in body:
        user.phone = body["phone"].strip() or None
    if "is_active" in body and caller_level < user.role_level:
        user.is_active = bool(body["is_active"])

    # Prevent role escalation
    if "role_id" in body:
        new_role = db.session.get(Role, body["role_id"])
        if not new_role or new_role.level <= caller_level:
            return error("Cannot assign equal or higher-authority role.", 403)
        user.role_id = body["role_id"]

    log_action("UPDATE", "User", str(user.id), old_data=old_data, new_data=user.to_dict())
    db.session.commit()
    return success(data=user.to_dict(), message="User updated.")


# ---------------------------------------------------------------------------
# DELETE /users/<user_id>  — soft delete (deactivate)
# ---------------------------------------------------------------------------
@users_bp.delete("/<uuid:user_id>")
@require_level(max_level=2)   # Only NSH (1) and Zonal Manager (2) can delete
@same_org_required
def delete_user(user_id):
    org_id = _org_id()
    user   = User.query.filter_by(id=user_id, org_id=org_id).first()
    if not user:
        return error("User not found.", 404)

    old_data      = user.to_dict()
    user.is_active = False
    log_action("DELETE", "User", str(user.id), old_data=old_data)
    db.session.commit()
    return success(message="User deactivated.")
