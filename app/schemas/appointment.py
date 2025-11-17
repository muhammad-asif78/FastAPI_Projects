from pydantic import BaseModel
from datetime import datetime
from enum import Enum
from typing import Optional


class AppointmentStatus(str, Enum):
    Pending = "Pending"
    Completed = "Completed"
    Cancelled = "Cancelled"

class AppointmentCreate(BaseModel):
    patient_name: str
    time: datetime
    doctor_id: int


class AppointmentRead(BaseModel):
    id: int
    patient_name: str
    time: datetime
    doctor_id: int
    status: AppointmentStatus
    created_by: int

    class Config:
        orm_mode = True

class AppointmentUpdateStatus(BaseModel):
    status: AppointmentStatus
