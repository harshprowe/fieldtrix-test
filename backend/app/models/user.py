import uuid
from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id        = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=False, index=True)
    role_id       = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False, index=True)
    manager_id    = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    email         = db.Column(db.String(255), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name    = db.Column(db.String(100), nullable=False)
    last_name     = db.Column(db.String(100), nullable=False)
    phone         = db.Column(db.String(20))
    is_active     = db.Column(db.Boolean, nullable=False, default=True)
    last_login_at = db.Column(db.DateTime(timezone=True))
    created_at    = db.Column(db.DateTime(timezone=True), server_default=db.func.now())
    updated_at    = db.Column(db.DateTime(timezone=True), server_default=db.func.now(), onupdate=db.func.now())

    __table_args__ = (
        db.UniqueConstraint("org_id", "email", name="uq_users_org_email"),
    )

    # ---------------------------------------------------------------- Relations
    organization  = db.relationship("Organization", back_populates="users")
    role          = db.relationship("Role", back_populates="users")
    manager       = db.relationship("User", remote_side="User.id", foreign_keys=[manager_id], backref="subordinates")
    refresh_tokens = db.relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan", lazy="dynamic")

    # ---------------------------------------------------------------- Helpers
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def role_level(self) -> int:
        return self.role.level if self.role else 99

    def has_permission(self, permission_name: str) -> bool:
        return self.role.can(permission_name) if self.role else False

    def to_dict(self, include_sensitive=False):
        data = {
            "id":           str(self.id),
            "org_id":       str(self.org_id),
            "organization": self.organization.to_dict() if self.organization else None,
            "email":        self.email,
            "first_name":   self.first_name,
            "last_name":    self.last_name,
            "full_name":    self.full_name,
            "phone":        self.phone,
            "is_active":    self.is_active,
            "role":         self.role.to_dict() if self.role else None,
            "manager_id":   str(self.manager_id) if self.manager_id else None,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "created_at":   self.created_at.isoformat() if self.created_at else None,
        }
        return data

    def __repr__(self):
        return f"<User {self.email}>"
