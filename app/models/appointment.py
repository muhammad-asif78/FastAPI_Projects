from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime
import enum

from app.schemas.appointment import AppointmentStatus


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String, nullable=False)
    time = Column(DateTime, default=datetime.utcnow)
    doctor_id = Column(Integer, ForeignKey("users.id"))
    status = Column(Enum(AppointmentStatus), default=AppointmentStatus.Pending)
    created_by = Column(Integer, ForeignKey("users.id"))

    # Relationships
    doctor = relationship(
        "User",
        foreign_keys=[doctor_id],
        back_populates="appointments"
    )
    creator = relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_appointments"
    )
