from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=6, max_length=128)
    role: UserRole = UserRole.STUDENT


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class StudentProfileOut(BaseModel):
    skill_level: str
    learning_goals: str
    interests: str
    preferred_pace: str
    bio: str

    model_config = {"from_attributes": True}


class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    skill_level: Optional[str] = None
    learning_goals: Optional[str] = None
    interests: Optional[str] = None
    preferred_pace: Optional[str] = None
    bio: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    student_profile: Optional[StudentProfileOut] = None

    model_config = {"from_attributes": True}
