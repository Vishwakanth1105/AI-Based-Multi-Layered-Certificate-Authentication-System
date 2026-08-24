# Import all models so Base.metadata knows every table (needed by create_all).
from app.db.session import Base  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401
from app.models.certificate import Certificate, CertificateStatus  # noqa: F401
from app.models.report import VerificationReport  # noqa: F401
from app.models.audit_log import AuditLog  # noqa: F401
