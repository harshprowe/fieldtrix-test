from app.extensions import db

VALID_ACTIONS = ("CREATE", "UPDATE", "DELETE")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id          = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    org_id      = db.Column(db.UUID(as_uuid=True), nullable=False, index=True)
    user_id     = db.Column(db.UUID(as_uuid=True), nullable=True, index=True)  # NULL = system
    action      = db.Column(db.String(10), nullable=False)
    entity_type = db.Column(db.String(100), nullable=False, index=True)
    entity_id   = db.Column(db.Text, nullable=False)
    old_data    = db.Column(db.JSON)   # None on CREATE
    new_data    = db.Column(db.JSON)   # None on DELETE
    ip_address  = db.Column(db.String(45))
    user_agent  = db.Column(db.Text)
    created_at  = db.Column(db.DateTime(timezone=True), server_default=db.func.now(), index=True)

    def to_dict(self):
        return {
            "id":          self.id,
            "org_id":      str(self.org_id),
            "user_id":     str(self.user_id) if self.user_id else None,
            "action":      self.action,
            "entity_type": self.entity_type,
            "entity_id":   self.entity_id,
            "old_data":    self.old_data,
            "new_data":    self.new_data,
            "ip_address":  self.ip_address,
            "created_at":  self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<AuditLog {self.action} {self.entity_type}:{self.entity_id}>"
