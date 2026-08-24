import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text  # type: ignore
from sqlalchemy.orm import relationship  # type: ignore

from app.core.types import GUID
from app.db.session import Base


class VerificationReport(Base):
    __tablename__ = "verification_reports"

    report_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    certificate_id = Column(GUID(), ForeignKey("certificates.certificate_id"), nullable=False, unique=True)
    result = Column(String(50), nullable=False)  # "Authentic" | "Suspicious" | "Tampered"
    explanation = Column(Text)
    confidence_score = Column(Float, nullable=False)
    extracted_data = Column(Text)  # JSON string of extracted certificate data
    created_at = Column(DateTime, default=datetime.utcnow)

    certificate = relationship("Certificate", back_populates="verification_report")

    def to_dict(self):
        return {
            "report_id": str(self.report_id),
            "certificate_id": str(self.certificate_id),
            "result": self.result,
            "explanation": self.explanation,
            "confidence_score": self.confidence_score,
            "extracted_data": self.extracted_data,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
