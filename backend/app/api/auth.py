from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.user import User, UserRole
from app.schemas.user import TokenResponse, UserLogin, UserRegister, UserResponse

router = APIRouter()


def log_action(db: Session, user_id: str, action: str, request: Request) -> None:
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    )
    db.commit()


def _token_response(user: User) -> TokenResponse:
    access_token = create_access_token(
        data={"sub": str(user.user_id), "role": user.role.value},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            user_id=str(user.user_id),
            email=user.email,
            name=user.name,
            role=user.role.value,
            verified=user.verified,
            created_at=user.created_at,
        ),
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, request: Request, db: Session = Depends(get_db)):
    """Register a new recruiter account.

    Accounts created here are always role=recruiter; admins are provisioned
    out-of-band via scripts/create_admin.py.
    """
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        role=UserRole.RECRUITER,  # forced server-side; never client-supplied
        verified=True,  # no email infrastructure yet; admins can revoke via /admin
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    log_action(db, str(new_user.user_id), f"User registered with role: {new_user.role.value}", request)
    return _token_response(new_user)


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, request: Request, db: Session = Depends(get_db)):
    """Authenticate with email + password. Generic error to prevent user enumeration."""
    user = db.query(User).filter(User.email == credentials.email).first()

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    log_action(db, str(user.user_id), "User logged in successfully", request)
    return _token_response(user)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return UserResponse(
        user_id=str(current_user.user_id),
        email=current_user.email,
        name=current_user.name,
        role=current_user.role.value,
        verified=current_user.verified,
        created_at=current_user.created_at,
    )


@router.post("/logout")
async def logout(request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Logout (client discards the token server-side is a no-op)."""
    log_action(db, str(current_user.user_id), "User logged out", request)
    return {"message": "Logged out successfully"}
