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

    # Login always queries public.users (which has org_id)
    # This ensures we can identify which org the user belongs to
    from sqlalchemy import text
    result = db.session.execute(text("""
        SELECT id, email, password_hash, org_id, role_id, first_name, last_name
        FROM public.users
        WHERE email = :email AND is_active = TRUE
    """), {"email": email}).fetchone()
    
    if not result:
        return error("Invalid email or password.", 401)
    
    user_id, user_email, password_hash, org_id, role_id, first_name, last_name = result
    
    if not bcrypt.check_password_hash(password_hash, password):
        return error("Invalid email or password.", 401)
    
    # Get organization for schema_name and role for level
    from app.models.organization import Organization
    from app.models.role import Role
    org = db.session.get(Organization, org_id)
    role = db.session.get(Role, role_id)
    
    if not org:
        return error("Organization not found.", 404)

    # Build JWT claims with role info for RBAC checks without a DB hit
    additional_claims = {
        "org_id":     str(org_id),
        "role_id":    role_id,
        "role_level": role.level if role else 99,
        "role_name":  role.name if role else None,
    }

    access_token  = create_access_token(identity=str(user_id), additional_claims=additional_claims)
    refresh_token = create_refresh_token(identity=str(user_id), additional_claims=additional_claims)

    # Persist hashed refresh token in public schema (shared across all orgs for this user)
    from flask import current_app
    ttl = current_app.config.get("JWT_REFRESH_TOKEN_EXPIRES_SECONDS", 604800)
    
    # Store refresh token in public schema
    db.session.execute(text(""" 
        INSERT INTO public.refresh_tokens (user_id, token_hash, expires_at, ip_address, user_agent, issued_at)
        VALUES (:user_id, :token_hash, :expires_at, :ip_address, :user_agent, CURRENT_TIMESTAMP)
    """), {
        "user_id": user_id,
        "token_hash": RefreshToken.hash_token(refresh_token),
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=ttl),
        "ip_address": _get_ip(),
        "user_agent": request.headers.get("User-Agent", "")[:500],
    })
    
    # Update last login
    db.session.execute(text("""
        UPDATE public.users SET last_login_at = CURRENT_TIMESTAMP WHERE id = :user_id
    """), {"user_id": user_id})
    db.session.commit()
    
    # Build user dict for response (with nested role object)
    user_dict = {
        "id": str(user_id),
        "email": user_email,
        "first_name": first_name,
        "last_name": last_name,
        "role_id": role_id,
        "role": {
            "id": role_id,
            "name": role.name if role else None,
            "level": role.level if role else 99,
        },
        "org_id": str(org_id),
        "organization": org.to_dict() if org else None,
    }

    return success(
        data={
            "access_token":  access_token,
            "refresh_token": refresh_token,
            "user":          user_dict,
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

    # Check refresh token in public schema
    from sqlalchemy import text
    token_result = db.session.execute(text("""
        SELECT user_id, expires_at, revoked
        FROM public.refresh_tokens
        WHERE token_hash = :token_hash
    """), {"token_hash": token_hash}).fetchone()
    
    if not token_result or token_result[2]:  # revoked
        return error("Refresh token is invalid or has been revoked.", 401)
    
    if datetime.now(timezone.utc) > token_result[1]:  # expired
        return error("Refresh token has expired.", 401)
    
    user_id = token_result[0]
    
    # Get user from public schema
    user_result = db.session.execute(text("""
        SELECT id, org_id, role_id, is_active
        FROM public.users
        WHERE id = :user_id
    """), {"user_id": user_id}).fetchone()
    
    if not user_result or not user_result[3]:  # not active
        return error("User not found or inactive.", 401)
    
    # Get role info
    from app.models.role import Role
    role = db.session.get(Role, user_result[2])
    
    additional_claims = {
        "org_id":     str(user_result[1]),
        "role_id":    user_result[2],
        "role_level": role.level if role else 99,
        "role_name":  role.name if role else None,
    }
    new_access = create_access_token(identity=str(user_id), additional_claims=additional_claims)
    return success(data={"access_token": new_access}, message="Token refreshed.")


# ---------------------------------------------------------------------------
# POST /auth/logout
# ---------------------------------------------------------------------------
@auth_bp.post("/logout")
def logout():
    from sqlalchemy import text
    body = request.get_json(silent=True) or {}
    token_val = body.get("refresh_token") or ""
    if token_val:
        token_hash = RefreshToken.hash_token(token_val)
        # Revoke token in public schema
        db.session.execute(text("""
            UPDATE public.refresh_tokens 
            SET revoked = TRUE, revoked_at = CURRENT_TIMESTAMP
            WHERE token_hash = :token_hash AND revoked = FALSE
        """), {"token_hash": token_hash})
        db.session.commit()
    return success(message="Logged out successfully.")


# ---------------------------------------------------------------------------
# GET /auth/me
# ---------------------------------------------------------------------------
@auth_bp.get("/me")
@require_active_user
def me():
    from sqlalchemy import text
    user_id = get_jwt_identity()
    
    # Query public.users for user data
    result = db.session.execute(text("""
        SELECT u.id, u.email, u.first_name, u.last_name, u.phone, u.role_id, u.org_id, 
               u.is_active, u.last_login_at, u.created_at, u.updated_at
        FROM public.users u
        WHERE u.id = :user_id
    """), {"user_id": user_id}).fetchone()
    
    if not result:
        return error("User not found.", 404)
    
    # Get related data
    from app.models.role import Role
    from app.models.organization import Organization
    
    role = db.session.get(Role, result[5])
    org = db.session.get(Organization, result[6])
    
    data = {
        "id": str(result[0]),
        "email": result[1],
        "first_name": result[2],
        "last_name": result[3],
        "phone": result[4],
        "role_id": result[5],
        "role": {
            "id": result[5],
            "name": role.name if role else None,
            "level": role.level if role else 99,
        },
        "org_id": str(result[6]),
        "organization": org.to_dict() if org else None,
        "is_active": result[7],
        "last_login_at": result[8].isoformat() if result[8] else None,
        "created_at": result[9].isoformat() if result[9] else None,
        "updated_at": result[10].isoformat() if result[10] else None,
        "permissions": [p.name for p in role.permissions] if role else []
    }
    return success(data=data)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_ip():
    fwd = request.headers.get("X-Forwarded-For")
    return fwd.split(",")[0].strip() if fwd else request.remote_addr or ""
