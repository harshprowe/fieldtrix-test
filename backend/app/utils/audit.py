"""
Audit logging utility.
Call log_action(...) inside any service / route that modifies data.
"""
from __future__ import annotations
from typing import Any, Optional
from flask import request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.models.audit_log import AuditLog


def log_action(
    action: str,            # 'CREATE' | 'UPDATE' | 'DELETE'
    entity_type: str,       # e.g. 'User', 'Organization'
    entity_id: Any,
    new_data: Optional[dict] = None,
    old_data: Optional[dict] = None,
    org_id: Optional[str] = None,
    user_id: Optional[str] = None,
) -> AuditLog:
    """
    Persist a CUD audit entry.  Silently swallows errors so that a logging
    failure never breaks the primary operation — errors are printed instead.
    """
    try:
        # Pull from JWT context when not explicitly supplied
        claims = get_jwt()
        _org_id  = org_id  or claims.get("org_id")
        _user_id = user_id or get_jwt_identity()

        entry = AuditLog(
            org_id      = _org_id,
            user_id     = _user_id,
            action      = action.upper(),
            entity_type = entity_type,
            entity_id   = str(entity_id),
            old_data    = old_data,
            new_data    = new_data,
            ip_address  = _get_ip(),
            user_agent  = request.headers.get("User-Agent", "")[:500],
        )
        db.session.add(entry)
        # NOTE: caller commits the session (so audit is in the same transaction)
        return entry
    except Exception as exc:  # pragma: no cover
        print(f"[AUDIT] Failed to write audit log: {exc}")
        return None


def _get_ip() -> str:
    """Extract real client IP, respecting X-Forwarded-For."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or ""
