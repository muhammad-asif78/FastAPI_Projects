from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.user import User, UserRole
from app.schemas import user as user_schema
from app.core.database import get_db
from app.core.utils import security
from app.dependencies.auth import require_role, get_current_user

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(require_role(["Admin"]))]  # Only Admin can access these routes
)

@router.post("/", response_model=user_schema.UserRead, status_code=status.HTTP_201_CREATED)
def create_user(user_in: user_schema.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = security.hash_password(user_in.password)
    new_user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        role=user_in.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.get("/", response_model=List[user_schema.UserRead])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


@router.get("/{user_id}", response_model=user_schema.UserRead)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    return user_obj


@router.patch("/{user_id}", response_model=user_schema.UserRead)
def update_user(user_id: int, user_update: user_schema.UserUpdate, db: Session = Depends(get_db)):
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")

    if user_update.email:
        user_obj.email = user_update.email
    if user_update.password:
        user_obj.hashed_password = security.hash_password(user_update.password)
    if user_update.role:
        user_obj.role = user_update.role

    db.commit()
    db.refresh(user_obj)
    return user_obj



@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user_obj)
    db.commit()
    return {"detail": "User deleted successfully"}
