import uuid
from app.extensions import db


class Organization(db.Model):
    __tablename__ = "organizations"

    id          = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name        = db.Column(db.String(255), nullable=False)
    slug        = db.Column(db.String(100), unique=True, nullable=False)
    schema_name = db.Column(db.String(100), nullable=True)  # PostgreSQL schema for this org
    is_active   = db.Column(db.Boolean, nullable=False, default=True)
    created_at  = db.Column(db.DateTime(timezone=True), server_default=db.func.now())
    updated_at  = db.Column(db.DateTime(timezone=True), server_default=db.func.now(), onupdate=db.func.now())

    users = db.relationship("User", back_populates="organization", lazy="dynamic")

    def to_dict(self):
        return {
            "id":          str(self.id),
            "name":        self.name,
            "slug":        self.slug,
            "schema_name": self.schema_name,
            "is_active":   self.is_active,
            "created_at":  self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<Organization {self.slug}>"
