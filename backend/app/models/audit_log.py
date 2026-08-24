import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text  # type: ignore
from sqlalchemy.orm import relationship  # type: ignore

from app.core.types import GUID
from app.db.session import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    log_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.user_id"), nullable=False)
    action = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    ip_address = Column(String(45))
    user_agent = Column(String(500))

    user = relationship("User", back_populates="audit_logs")

    def to_dict(self):
        return {
            "log_id": str(self.log_id),
            "user_id": str(self.user_id),
            "action": self.action,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
        }
