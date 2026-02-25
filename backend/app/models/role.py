from app.extensions import db

# Association table
class RolePermission(db.Model):
    __tablename__ = "role_permissions"

    role_id       = db.Column(db.Integer, db.ForeignKey("roles.id",       ondelete="CASCADE"), primary_key=True)
    permission_id = db.Column(db.Integer, db.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)


class Permission(db.Model):
    __tablename__ = "permissions"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)   # e.g. 'user:create'
    description = db.Column(db.Text)
    category    = db.Column(db.String(100))

    roles = db.relationship("Role", secondary="role_permissions", back_populates="permissions")

    def to_dict(self):
        return {
            "id":          self.id,
            "name":        self.name,
            "description": self.description,
            "category":    self.category,
        }


class Role(db.Model):
    __tablename__ = "roles"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    level       = db.Column(db.SmallInteger, unique=True, nullable=False)  # 1 = highest authority
    description = db.Column(db.Text)
    created_at  = db.Column(db.DateTime(timezone=True), server_default=db.func.now())

    users       = db.relationship("User", back_populates="role", lazy="dynamic")
    permissions = db.relationship("Permission", secondary="role_permissions", back_populates="roles")

    # ------------------------------------------------------------------ helpers
    def can(self, permission_name: str) -> bool:
        """Check if this role has a specific named permission."""
        return any(p.name == permission_name for p in self.permissions)

    def can_manage(self, other_level: int) -> bool:
        """A role can manage roles at a higher level number (lower authority)."""
        return self.level < other_level

    def to_dict(self):
        return {
            "id":          self.id,
            "name":        self.name,
            "level":       self.level,
            "description": self.description,
            "permissions": [p.name for p in self.permissions],
        }

    def __repr__(self):
        return f"<Role L{self.level} {self.name}>"
