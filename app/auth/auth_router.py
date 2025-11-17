# app/auth/auth_router.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.models.user import User
from app.core.utils import security
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])
bearer = HTTPBearer()


# User registers normally
class RegisterRequest(BaseModel):
    email: str
    password: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ✔ Register User
@router.post("/register", status_code=201)
def register_user(req: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == req.email).first()
    if exists:
        raise HTTPException(400, "Email already registered")

    new_user = User(
        email=req.email,
        hashed_password=security.hash_password(req.password),
        role=req.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered", "user_id": new_user.id}


# ✔ Login → return token ONLY
@router.post("/token", response_model=TokenResponse)
def login(req: RegisterRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()

    if not user or not security.verify_password(req.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")

    token = security.create_access_token({
        "id": user.id,
        "email": user.email,
        "role": user.role,
    })

    return {"access_token": token, "token_type": "bearer"}


# ✔ Get current user from Bearer token
@router.get("/me")
def me(current_user=Depends(get_current_user)):
    return {"user": current_user}
