import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, String, Text  # type: ignore
from sqlalchemy.orm import relationship  # type: ignore

from app.core.types import GUID
from app.db.session import Base


class CertificateStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    VERIFIED = "verified"
    REJECTED = "rejected"


class Certificate(Base):
    __tablename__ = "certificates"

    certificate_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.user_id"), nullable=False)
    file_path = Column(Text, nullable=False)
    file_name = Column(String(255))
    status = Column(
        SQLEnum(CertificateStatus, native_enum=False),
        default=CertificateStatus.UPLOADED,
        nullable=False,
    )
    upload_date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="certificates")
    verification_report = relationship(
        "VerificationReport",
        back_populates="certificate",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "certificate_id": str(self.certificate_id),
            "user_id": str(self.user_id),
            "file_name": self.file_name,
            "status": self.status.value if self.status else None,
            "upload_date": self.upload_date.isoformat() if self.upload_date else None,
        }
