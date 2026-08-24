from fastapi import APIRouter, Depends, HTTPException, Request, status  # type: ignore
from pydantic import BaseModel  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.api.deps import get_current_verified_user
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate, CertificateStatus
from app.models.report import VerificationReport
from app.models.user import User
from app.services import verification

router = APIRouter()


class VerifyRequest(BaseModel):
    certificate_id: str


class VerifyResponse(BaseModel):
    report_id: str
    certificate_id: str
    result: str
    explanation: str
    confidence_score: float
    message: str


@router.get("/status")
async def verification_status():
    """Report whether the AI/OCR stack is installed on this server."""
    return verification.status()


@router.post("/", response_model=VerifyResponse)
async def verify_certificate(
    verify_request: VerifyRequest,
    request: Request,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    if not verification.AI_AVAILABLE:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=verification.INSTALL_HINT)

    certificate = (
        db.query(Certificate)
        .filter(
            Certificate.certificate_id == verify_request.certificate_id,
            Certificate.user_id == current_user.user_id,
        )
        .first()
    )
    if not certificate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")

    existing_report = (
        db.query(VerificationReport).filter(VerificationReport.certificate_id == certificate.certificate_id).first()
    )
    if existing_report:
        return VerifyResponse(
            report_id=str(existing_report.report_id),
            certificate_id=str(existing_report.certificate_id),
            result=existing_report.result,
            explanation=existing_report.explanation or "",
            confidence_score=existing_report.confidence_score,
            message="Certificate already verified. Returning existing report.",
        )

    try:
        result = verification.run_verification(certificate.file_path)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Verification failed")

    certificate.status = (
        CertificateStatus.VERIFIED if result["result"] == "Authentic" else CertificateStatus.REJECTED
    )
    report = VerificationReport(
        certificate_id=certificate.certificate_id,
        result=result["result"],
        explanation=result["explanation"],
        confidence_score=result["confidence_score"],
        extracted_data=result["extracted_data"],
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    db.add(
        AuditLog(
            user_id=current_user.user_id,
            action=f"Verified certificate: {certificate.file_name} - Result: {result['result']}",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    )
    db.commit()

    return VerifyResponse(
        report_id=str(report.report_id),
        certificate_id=str(report.certificate_id),
        result=report.result,
        explanation=report.explanation or "",
        confidence_score=report.confidence_score,
        message="Certificate verification completed successfully.",
    )
