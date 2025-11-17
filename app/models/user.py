from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

from app.schemas.user import UserRole


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.Receptionist, nullable=False)

    # Relationship: one doctor can have many appointments (as doctor)
    appointments = relationship(
        "Appointment",
        back_populates="doctor",
        foreign_keys="Appointment.doctor_id"  # specify which FK to use
    )

    # Optional: appointments created by this user
    created_appointments = relationship(
        "Appointment",
        back_populates="creator",
        foreign_keys="Appointment.created_by"
    )
