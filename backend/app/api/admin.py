from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status  # type: ignore
from pydantic import BaseModel  # type: ignore
from sqlalchemy import func  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate
from app.models.report import VerificationReport
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter()


class AuditLogResponse(BaseModel):
    log_id: str
    user_id: str
    user_name: str
    user_email: str
    action: str
    timestamp: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class DashboardStats(BaseModel):
    total_users: int
    total_certificates: int
    total_verifications: int
    authentic_count: int
    tampered_count: int
    suspicious_count: int
    recent_activity_count: int


@router.get("/users", response_model=list[UserResponse])
async def get_all_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        UserResponse(
            user_id=str(u.user_id),
            email=u.email,
            name=u.name,
            role=u.role.value,
            verified=u.verified,
            created_at=u.created_at,
        )
        for u in users
    ]


@router.get("/logs", response_model=list[AuditLogResponse])
async def get_audit_logs(
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(AuditLog, User)
        .join(User, AuditLog.user_id == User.user_id)
        .order_by(AuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        AuditLogResponse(
            log_id=str(log.AuditLog.log_id),
            user_id=str(log.AuditLog.user_id),
            user_name=log.User.name,
            user_email=log.User.email,
            action=log.AuditLog.action,
            timestamp=log.AuditLog.timestamp.isoformat(),
            ip_address=log.AuditLog.ip_address,
            user_agent=log.AuditLog.user_agent,
        )
        for log in logs
    ]


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    yesterday = datetime.now(timezone.utc) - timedelta(days=1)
    counts = {
        "total_users": db.query(func.count(User.user_id)).scalar() or 0,
        "total_certificates": db.query(func.count(Certificate.certificate_id)).scalar() or 0,
        "total_verifications": db.query(func.count(VerificationReport.report_id)).scalar() or 0,
        "authentic_count": db.query(func.count(VerificationReport.report_id))
        .filter(VerificationReport.result == "Authentic")
        .scalar()
        or 0,
        "tampered_count": db.query(func.count(VerificationReport.report_id))
        .filter(VerificationReport.result == "Tampered")
        .scalar()
        or 0,
        "suspicious_count": db.query(func.count(VerificationReport.report_id))
        .filter(VerificationReport.result == "Suspicious")
        .scalar()
        or 0,
        "recent_activity_count": db.query(func.count(AuditLog.log_id))
        .filter(AuditLog.timestamp >= yesterday)
        .scalar()
        or 0,
    }
    return DashboardStats(**counts)


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if str(current_user.user_id) == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete your own account")

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    email = user.email
    db.delete(user)
    db.commit()
    return {"message": f"User {email} deleted successfully"}


@router.patch("/users/{user_id}/verify")
async def verify_user(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.verified = True
    db.commit()
    return {"message": f"User {user.email} verified successfully"}
