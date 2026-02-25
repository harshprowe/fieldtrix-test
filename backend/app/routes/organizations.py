"""
Organisation management routes.
Only National Sales Head (level 1) and above can manage org settings.
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt

from app.extensions import db
from app.models.organization import Organization
from app.middleware.rbac import require_level, require_active_user
from app.utils.responses import success, error
from app.utils.audit import log_action

orgs_bp = Blueprint("organizations", __name__, url_prefix="/organizations")


def _org_id():
    return get_jwt().get("org_id")


# ---------------------------------------------------------------------------
# GET /organizations/me  — current user's organisation details
# ---------------------------------------------------------------------------
@orgs_bp.get("/me")
@require_active_user
def my_org():
    org = Organization.query.filter_by(id=_org_id(), is_active=True).first()
    if not org:
        return error("Organisation not found.", 404)
    return success(data=org.to_dict())


# ---------------------------------------------------------------------------
# PATCH /organizations/me  — update org (NSH only)
# ---------------------------------------------------------------------------
@orgs_bp.patch("/me")
@require_level(max_level=1)
def update_org():
    org = Organization.query.filter_by(id=_org_id()).first()
    if not org:
        return error("Organisation not found.", 404)

    body     = request.get_json(silent=True) or {}
    old_data = org.to_dict()

    if "name" in body:
        org.name = body["name"].strip()

    log_action("UPDATE", "Organization", str(org.id), old_data=old_data, new_data=org.to_dict())
    db.session.commit()
    return success(data=org.to_dict(), message="Organisation updated.")
