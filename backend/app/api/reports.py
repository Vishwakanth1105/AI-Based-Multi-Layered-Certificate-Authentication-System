from fastapi import APIRouter, Depends, HTTPException, status  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.api.deps import get_current_verified_user
from app.db.session import get_db
from app.models.certificate import Certificate
from app.models.report import VerificationReport
from app.models.user import User, UserRole
from app.schemas.certificate import VerificationReportResponse

router = APIRouter()


def _report_response(report: VerificationReport) -> VerificationReportResponse:
    return VerificationReportResponse(
        report_id=str(report.report_id),
        certificate_id=str(report.certificate_id),
        result=report.result,
        explanation=report.explanation or "",
        confidence_score=report.confidence_score,
        extracted_data=report.extracted_data,
        created_at=report.created_at,
    )


def _can_access(certificate: Certificate, user: User) -> bool:
    return certificate.user_id == user.user_id or user.role == UserRole.ADMIN


@router.get("/", response_model=list[VerificationReportResponse])
async def get_all_reports(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    """All verification reports for the current user's certificates."""
    certificate_ids = [
        str(cid)
        for (cid,) in db.query(Certificate.certificate_id).filter(Certificate.user_id == current_user.user_id)
    ]
    reports = (
        db.query(VerificationReport)
        .filter(VerificationReport.certificate_id.in_(certificate_ids))
        .order_by(VerificationReport.created_at.desc())
        .all()
        if certificate_ids
        else []
    )
    return [_report_response(r) for r in reports]


@router.get("/certificate/{certificate_id}", response_model=VerificationReportResponse)
async def get_report_by_certificate(
    certificate_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    certificate = db.query(Certificate).filter(Certificate.certificate_id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")
    if not _can_access(certificate, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    report = db.query(VerificationReport).filter(VerificationReport.certificate_id == certificate_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification report not found for this certificate")

    return _report_response(report)


@router.get("/{report_id}", response_model=VerificationReportResponse)
async def get_report(
    report_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    report = db.query(VerificationReport).filter(VerificationReport.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    certificate = db.query(Certificate).filter(Certificate.certificate_id == report.certificate_id).first()
    if not certificate or not _can_access(certificate, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return _report_response(report)
