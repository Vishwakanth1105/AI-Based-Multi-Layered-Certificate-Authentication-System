"""Create an admin account interactively.

Usage (from backend/):
    python -m scripts.create_admin

Credentials are prompted - never hardcode them here. For non-interactive
environments set ADMIN_EMAIL / ADMIN_NAME / ADMIN_PASSWORD env vars.
"""
import getpass
import os
import sys

from app.core.security import get_password_hash
from app.db.base import User, UserRole  # noqa: F401 - ensures models are registered
from app.db.session import SessionLocal


def main() -> int:
    email = os.getenv("ADMIN_EMAIL") or input("Admin email: ").strip()
    name = os.getenv("ADMIN_NAME") or input("Admin name: ").strip()
    password = os.getenv("ADMIN_PASSWORD") or getpass.getpass("Admin password (min 8 chars): ")

    if not email or "@" not in email:
        print("Error: a valid email is required")
        return 1
    if not name:
        print("Error: name is required")
        return 1
    if len(password) < 8 and not os.getenv("ADMIN_PASSWORD"):
        print("Error: password must be at least 8 characters")
        return 1

    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == email).first():
            print(f"Error: user {email} already exists")
            return 1

        user = User(
            name=name,
            email=email,
            password_hash=get_password_hash(password),
            role=UserRole.ADMIN,
            verified=True,
        )
        db.add(user)
        db.commit()
        print(f"Admin account created for {email}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
