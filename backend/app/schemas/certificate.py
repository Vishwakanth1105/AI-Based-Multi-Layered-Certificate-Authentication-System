from datetime import datetime
from typing import Optional

from pydantic import BaseModel  # type: ignore


class CertificateUploadResponse(BaseModel):
    certificate_id: str
    user_id: str
    file_name: Optional[str]
    status: str
    upload_date: datetime
    message: str


class CertificateResponse(BaseModel):
    certificate_id: str
    user_id: str
    file_name: Optional[str]
    status: str
    upload_date: datetime

    class Config:
        from_attributes = True


class VerificationReportResponse(BaseModel):
    report_id: str
    certificate_id: str
    result: str
    explanation: str
    confidence_score: float
    extracted_data: Optional[str]
    created_at: datetime
