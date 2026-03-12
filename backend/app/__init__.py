"""
Fieldtrix Flask Application Factory
"""
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from app.config import get_config
from app.extensions import db, migrate, jwt, bcrypt, cors


def create_app(config_class=None):
    app = Flask(__name__)

    # ---------------------------------------------------------------- Config
    cfg = config_class or get_config()
    app.config.from_object(cfg)

    # Also store timedelta-compatible values for JWT
    from datetime import timedelta
    app.config["JWT_ACCESS_TOKEN_EXPIRES"]  = timedelta(seconds=app.config["JWT_ACCESS_TOKEN_EXPIRES_SECONDS"])
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(seconds=app.config["JWT_REFRESH_TOKEN_EXPIRES_SECONDS"])

    # ---------------------------------------------------------- Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(
        app,
        resources={r"/*": {"origins": app.config["ALLOWED_ORIGINS"]}},
        supports_credentials=True,
    )

    # ------------------------------------------------ JWT error handlers
    @jwt.expired_token_loader
    def expired_token(_jwt_header, _jwt_data):
        return jsonify({"ok": False, "message": "Token has expired."}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"ok": False, "message": f"Invalid token: {reason}"}), 422

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"ok": False, "message": "Authorization token is required."}), 401

    # ---------------------------------------------------------- Blueprints
    from app.routes import auth_bp, users_bp, orgs_bp, audit_bp, roles_bp, features_bp, analytics_bp, chatbot_bp

    api_prefix = "/api/v1"
    app.register_blueprint(auth_bp,  url_prefix=f"{api_prefix}/auth")
    app.register_blueprint(users_bp, url_prefix=f"{api_prefix}/users")
    app.register_blueprint(orgs_bp,  url_prefix=f"{api_prefix}/organizations")
    app.register_blueprint(audit_bp, url_prefix=f"{api_prefix}/audit")
    app.register_blueprint(roles_bp, url_prefix=f"{api_prefix}/roles")
    app.register_blueprint(features_bp, url_prefix=f"{api_prefix}/features")
    app.register_blueprint(analytics_bp)  # Already has url_prefix in blueprint definition
    app.register_blueprint(chatbot_bp)    # Already has url_prefix in blueprint definition

    # -------------------------------------------------- Root & Health check
    @app.get("/")
    def root():
        return jsonify({"message": "Fieldtrix API", "version": "1.0"}), 200

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # ------------------------------------ Register CLI seed command
    _register_commands(app)

    return app


def _register_commands(app: Flask):
    """Custom Flask CLI commands."""
    import click

    @app.cli.command("seed-permissions")
    def seed_permissions():
        """Seed permissions and assign them to roles."""
        from app.models.role import Role, Permission, RolePermission
        from app.permissions_config import ROLE_PERMISSIONS

        with app.app_context():
            # Upsert all permissions from config
            all_perms = {}
            for level_perms in ROLE_PERMISSIONS.values():
                for name, category, desc in level_perms:
                    p = Permission.query.filter_by(name=name).first()
                    if not p:
                        p = Permission(name=name, category=category, description=desc)
                        db.session.add(p)
                    all_perms[name] = p
            db.session.flush()

            # Fetch all permissions again to ensure IDs
            all_perms = {p.name: p.id for p in Permission.query.all()}

            # Assign permissions to roles
            for level, perm_configs in ROLE_PERMISSIONS.items():
                role = Role.query.filter_by(level=level).first()
                if not role:
                    click.echo(f"Role level {level} not found — run migrations first.")
                    continue

                # Remove old assignments
                db.session.query(RolePermission).filter_by(role_id=role.id).delete()
                
                # Add new assignments
                for name, _, _ in perm_configs:
                    if name in all_perms:
                        db.session.add(RolePermission(role_id=role.id, permission_id=all_perms[name]))

            db.session.commit()
            click.echo("✓ Permissions seeded successfully.")

    @app.cli.command("create-org")
    @click.argument("name")
    @click.argument("slug")
    @click.argument("admin_email")
    @click.argument("admin_password")
    def create_org(name, slug, admin_email, admin_password):
        """Bootstrap a new organisation with a National Sales Head account."""
        from app.models.organization import Organization
        from app.models.user import User
        from app.models.role import Role
        from app.extensions import bcrypt as _bcrypt

        with app.app_context():
            if Organization.query.filter_by(slug=slug).first():
                click.echo(f"Organisation '{slug}' already exists.")
                return

            org = Organization(name=name, slug=slug)
            db.session.add(org)
            db.session.flush()

            role = Role.query.filter_by(level=1).first()
            if not role:
                click.echo("No Level-1 role found. Run migrations + seed first.")
                return

            admin = User(
                org_id        = org.id,
                role_id       = role.id,
                email         = admin_email.lower(),
                password_hash = _bcrypt.generate_password_hash(admin_password).decode(),
                first_name    = "Admin",
                last_name     = name,
            )
            db.session.add(admin)
            db.session.commit()
            click.echo(f"Organisation '{name}' created with admin: {admin_email}")
