from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.appointment import Appointment, AppointmentStatus
from app.models.user import UserRole
from app.schemas import appointment as appointment_schema
from app.core.database import get_db
from app.dependencies.auth import require_role, get_current_user

router = APIRouter(
    prefix="/appointments",
    tags=["appointments"]
)

@router.post("/", response_model=appointment_schema.AppointmentRead)
def create_appointment(
    appointment_in: appointment_schema.AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role(["Receptionist"]))
):
    new_appointment = Appointment(
        patient_name=appointment_in.patient_name,
        time=appointment_in.time,
        doctor_id=appointment_in.doctor_id,
        status=AppointmentStatus.Pending,
        created_by=current_user["id"]
    )
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    return new_appointment


@router.get("/all", response_model=List[appointment_schema.AppointmentRead])
def get_all_appointments(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role(["Admin", "Receptionist"]))
):
    appointments = db.query(Appointment).all()
    return appointments


@router.get("/my", response_model=List[appointment_schema.AppointmentRead])
def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role(["Doctor"]))
):
    appointments = db.query(Appointment).filter(Appointment.doctor_id == current_user["id"]).all()
    return appointments

@router.patch("/{appointment_id}/status", response_model=appointment_schema.AppointmentRead)
def update_appointment_status(
    appointment_id: int,
    status_update: appointment_schema.AppointmentUpdateStatus,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role(["Doctor"]))
):
    appointment_obj = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment_obj:
        raise HTTPException(status_code=404, detail="Appointment not found")
    # Ensure doctor can update only their own appointments
    if appointment_obj.doctor_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="You cannot modify this appointment")

    appointment_obj.status = status_update.status
    db.commit()
    db.refresh(appointment_obj)
    return appointment_obj


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role(["Admin"]))
):
    appointment_obj = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment_obj:
        raise HTTPException(status_code=404, detail="Appointment not found")

    db.delete(appointment_obj)
    db.commit()
    return {"detail": "Appointment deleted successfully"}
