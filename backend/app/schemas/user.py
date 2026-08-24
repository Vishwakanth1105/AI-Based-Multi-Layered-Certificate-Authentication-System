from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field  # type: ignore


class UserRegister(BaseModel):
    """Public registration payload.

    Note: no `role` field on purpose - accounts created through this
    endpoint are always recruiters. Admins are provisioned via
    `python -m scripts.create_admin`.
    """

    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    user_id: str
    email: str
    name: str
    role: str
    verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
