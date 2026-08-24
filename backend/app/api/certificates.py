import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, status  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.api.deps import get_current_verified_user
from app.core.config import settings
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate, CertificateStatus
from app.models.user import User
from app.schemas.certificate import CertificateResponse, CertificateUploadResponse

router = APIRouter()

settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


def _validate_file(file: UploadFile) -> str:
    """Validate extension + return the normalized extension."""
    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type .{ext or '(none)'} not allowed. Allowed types: {', '.join(sorted(settings.allowed_extensions))}",
        )
    return ext


@router.post("/upload", response_model=CertificateUploadResponse)
async def upload_certificate(
    request: Request,
    file: UploadFile,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    """Upload a certificate (PDF/image, size-capped) for later verification."""
    ext = _validate_file(file)

    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE / 1024 / 1024:.0f}MB",
        )

    # Store under a random UUID name; never trust the client-provided filename for the path
    file_path = str(settings.UPLOAD_FOLDER / f"{uuid.uuid4()}.{ext}")
    try:
        with open(file_path, "wb") as buffer:
            while chunk := file.file.read(1024 * 1024):
                buffer.write(chunk)
    except OSError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store uploaded file",
        )

    certificate = Certificate(
        user_id=current_user.user_id,
        file_path=file_path,
        file_name=file.filename,
        status=CertificateStatus.UPLOADED,
    )
    db.add(certificate)
    db.commit()
    db.refresh(certificate)

    db.add(
        AuditLog(
            user_id=current_user.user_id,
            action=f"Uploaded certificate: {file.filename}",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    )
    db.commit()

    return CertificateUploadResponse(
        certificate_id=str(certificate.certificate_id),
        user_id=str(certificate.user_id),
        file_name=certificate.file_name,
        status=certificate.status.value,
        upload_date=certificate.upload_date,
        message="Certificate uploaded successfully. You can now verify it.",
    )


@router.get("/", response_model=list[CertificateResponse])
async def get_certificates(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    certificates = (
        db.query(Certificate)
        .filter(Certificate.user_id == current_user.user_id)
        .order_by(Certificate.upload_date.desc())
        .all()
    )
    return [
        CertificateResponse(
            certificate_id=str(cert.certificate_id),
            user_id=str(cert.user_id),
            file_name=cert.file_name,
            status=cert.status.value,
            upload_date=cert.upload_date,
        )
        for cert in certificates
    ]


@router.get("/{certificate_id}", response_model=CertificateResponse)
async def get_certificate(
    certificate_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    certificate = (
        db.query(Certificate)
        .filter(Certificate.certificate_id == certificate_id, Certificate.user_id == current_user.user_id)
        .first()
    )
    if not certificate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")

    return CertificateResponse(
        certificate_id=str(certificate.certificate_id),
        user_id=str(certificate.user_id),
        file_name=certificate.file_name,
        status=certificate.status.value,
        upload_date=certificate.upload_date,
    )


@router.delete("/{certificate_id}")
async def delete_certificate(
    certificate_id: str,
    request: Request,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db),
):
    certificate = (
        db.query(Certificate)
        .filter(Certificate.certificate_id == certificate_id, Certificate.user_id == current_user.user_id)
        .first()
    )
    if not certificate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")

    import os

    if os.path.exists(certificate.file_path):
        os.remove(certificate.file_path)

    db.delete(certificate)
    db.commit()

    db.add(
        AuditLog(
            user_id=current_user.user_id,
            action=f"Deleted certificate: {certificate.file_name}",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    )
    db.commit()

    return {"message": "Certificate deleted successfully"}
