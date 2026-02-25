"""
Authentication routes:
  POST /auth/login          — issue access + refresh tokens
  POST /auth/refresh        — exchange refresh token for new access token
  POST /auth/logout         — revoke refresh token
  GET  /auth/me             — current user profile + permissions
"""
from datetime import datetime, timezone, timedelta
from flask import Blueprint, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    get_jwt,
    verify_jwt_in_request,
)

from app.extensions import db, bcrypt
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.middleware.rbac import require_active_user
from app.utils.responses import success, error

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ---------------------------------------------------------------------------
# POST /auth/login
# ---------------------------------------------------------------------------
@auth_bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    email    = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    if not email or not password:
        return error("Email and password are required.", 400)

    user = User.query.filter_by(email=email, is_active=True).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return error("Invalid email or password.", 401)

    # Build JWT claims with role info for RBAC checks without a DB hit
    additional_claims = {
        "org_id":     str(user.org_id),
        "role_id":    user.role_id,
        "role_level": user.role_level,
        "role_name":  user.role.name if user.role else None,
    }

    access_token  = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=additional_claims)

    # Persist hashed refresh token for revocation support
    from flask import current_app
    ttl = current_app.config.get("JWT_REFRESH_TOKEN_EXPIRES_SECONDS", 604800)
    rt = RefreshToken(
        user_id    = user.id,
        token_hash = RefreshToken.hash_token(refresh_token),
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl),
        ip_address = _get_ip(),
        user_agent = request.headers.get("User-Agent", "")[:500],
    )
    user.last_login_at = datetime.now(timezone.utc)
    db.session.add(rt)
    db.session.commit()

    return success(
        data={
            "access_token":  access_token,
            "refresh_token": refresh_token,
            "user":          user.to_dict(),
        },
        message="Login successful.",
    )


# ---------------------------------------------------------------------------
# POST /auth/refresh
# ---------------------------------------------------------------------------
@auth_bp.post("/refresh")
def refresh():
    try:
        verify_jwt_in_request(refresh=True)
    except Exception:
        return error("Invalid or expired refresh token.", 401)

    raw_token  = request.get_json(silent=True) or {}
    token_val  = raw_token.get("refresh_token") or ""
    token_hash = RefreshToken.hash_token(token_val) if token_val else None

    if not token_hash:
        return error("refresh_token is required in request body.", 400)

    stored = RefreshToken.query.filter_by(token_hash=token_hash).first()
    if not stored or not stored.is_valid:
        return error("Refresh token is invalid or has been revoked.", 401)

    user = db.session.get(User, get_jwt_identity())
    if not user or not user.is_active:
        return error("User not found or inactive.", 401)

    additional_claims = {
        "org_id":     str(user.org_id),
        "role_id":    user.role_id,
        "role_level": user.role_level,
        "role_name":  user.role.name if user.role else None,
    }
    new_access = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    return success(data={"access_token": new_access}, message="Token refreshed.")


# ---------------------------------------------------------------------------
# POST /auth/logout
# ---------------------------------------------------------------------------
@auth_bp.post("/logout")
def logout():
    body = request.get_json(silent=True) or {}
    token_val = body.get("refresh_token") or ""
    if token_val:
        token_hash = RefreshToken.hash_token(token_val)
        stored = RefreshToken.query.filter_by(token_hash=token_hash).first()
        if stored and not stored.revoked:
            stored.revoke()
            db.session.commit()
    return success(message="Logged out successfully.")


# ---------------------------------------------------------------------------
# GET /auth/me
# ---------------------------------------------------------------------------
@auth_bp.get("/me")
@require_active_user
def me():
    user_id = get_jwt_identity()
    user    = db.session.get(User, user_id)
    if not user:
        return error("User not found.", 404)

    data = user.to_dict()
    data["permissions"] = [p.name for p in user.role.permissions] if user.role else []
    return success(data=data)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_ip():
    fwd = request.headers.get("X-Forwarded-For")
    return fwd.split(",")[0].strip() if fwd else request.remote_addr or ""
