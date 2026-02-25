import uuid
import hashlib
from datetime import datetime, timezone
from app.extensions import db


class RefreshToken(db.Model):
    __tablename__ = "refresh_tokens"

    id         = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id    = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = db.Column(db.String(255), unique=True, nullable=False)
    issued_at  = db.Column(db.DateTime(timezone=True), server_default=db.func.now())
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    revoked    = db.Column(db.Boolean, nullable=False, default=False)
    revoked_at = db.Column(db.DateTime(timezone=True))
    ip_address = db.Column(db.String(45))   # supports IPv6
    user_agent = db.Column(db.Text)

    user = db.relationship("User", back_populates="refresh_tokens")

    # ---------------------------------------------------------------- helpers
    @staticmethod
    def hash_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode()).hexdigest()

    @property
    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > self.expires_at

    @property
    def is_valid(self) -> bool:
        return not self.revoked and not self.is_expired

    def revoke(self):
        self.revoked    = True
        self.revoked_at = datetime.now(timezone.utc)

    def __repr__(self):
        return f"<RefreshToken user={self.user_id} revoked={self.revoked}>"
