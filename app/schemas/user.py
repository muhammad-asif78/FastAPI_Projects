from pydantic import BaseModel, EmailStr, constr
from enum import Enum
from typing import Optional

class UserRole(str, Enum):
    Admin = "Admin"
    Doctor = "Doctor"
    Receptionist = "Receptionist"


class UserCreate(BaseModel):
    email: EmailStr
    password: constr(min_length=5, max_length=72)
    role: UserRole


class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    class Config:
        orm_mode = True


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[constr(min_length=5, max_length=72)] = None
    role: Optional[UserRole] = None

    def dict(self, *args, **kwargs):
        data = super().dict(*args, **kwargs)
        if data.get("password"):
            data["password"] = data["password"][:72]
        return data
