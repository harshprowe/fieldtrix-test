"""
Audit log query routes.
Only management levels (1-3) may query the audit trail.
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt

from app.extensions import db
from app.models.audit_log import AuditLog
from app.middleware.rbac import require_level
from app.utils.responses import success, error

audit_bp = Blueprint("audit", __name__, url_prefix="/audit")


def _org_id():
    return get_jwt().get("org_id")


# ---------------------------------------------------------------------------
# GET /audit  — paginated audit log for the org
# ---------------------------------------------------------------------------
@audit_bp.get("/")
@require_level(max_level=3)   # NSH, Zonal, Regional can view
def list_audit():
    org_id   = _org_id()
    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 50, type=int), 200)

    # Optional filters
    entity_type = request.args.get("entity_type")
    action      = request.args.get("action")
    user_id     = request.args.get("user_id")

    q = AuditLog.query.filter_by(org_id=org_id)
    if entity_type:
        q = q.filter_by(entity_type=entity_type)
    if action:
        q = q.filter_by(action=action.upper())
    if user_id:
        q = q.filter_by(user_id=user_id)

    q    = q.order_by(AuditLog.created_at.desc())
    paged = q.paginate(page=page, per_page=per_page, error_out=False)

    return success(data={
        "logs":  [log.to_dict() for log in paged.items],
        "total": paged.total,
        "page":  paged.page,
        "pages": paged.pages,
    })
