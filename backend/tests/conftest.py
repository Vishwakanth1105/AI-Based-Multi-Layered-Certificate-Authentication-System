"""Pytest fixtures: isolated SQLite DB + FastAPI TestClient per session."""
import os
import sys
import tempfile
from pathlib import Path

import pytest  # type: ignore

# Must be importable before app.settings is imported (JWT secret is required).
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ["UPLOAD_FOLDER"] = tempfile.mkdtemp(prefix="credbuddy_test_uploads_")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # type: ignore
from sqlalchemy import create_engine  # type: ignore
from sqlalchemy.orm import sessionmaker  # type: ignore
from sqlalchemy.pool import StaticPool  # type: ignore

from app.db.base import Base, User, UserRole
from app.core.security import get_password_hash
from app.db.session import get_db


@pytest.fixture(scope="session")
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    from app.main import app

    def _override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db

    # Seed one admin + one recruiter for role-gating tests.
    db = TestingSession()
    db.add(
        User(
            name="Test Admin",
            email="admin@cbtest.dev",
            password_hash=get_password_hash("AdminPass123"),
            role=UserRole.ADMIN,
            verified=True,
        )
    )
    db.add(
        User(
            name="Test Recruiter",
            email="recruiter@cbtest.dev",
            password_hash=get_password_hash("RecruiterPass123"),
            role=UserRole.RECRUITER,
            verified=True,
        )
    )
    db.commit()
    db.close()

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


def auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}
