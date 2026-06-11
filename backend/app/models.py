from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterUser(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=120)
    photo_url: str | None = None
    identity_document_url: str | None = None


class LoginRequest(BaseModel):
    email: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=120)


class AdminLoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=120)


class VerifyUserRequest(BaseModel):
    admin_id: int
    action: Literal["approved", "rejected"]
    note: str | None = None


class CreateIdeaRequest(BaseModel):
    user_id: int
    city: str = Field(min_length=1, max_length=120)
    activity: str = Field(min_length=1, max_length=80)
    start_time: datetime
    duration_minutes: int = Field(gt=0, le=1440)
