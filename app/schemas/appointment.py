from datetime import date, time
from pydantic import BaseModel, ConfigDict, Field, StrictStr
from app.constants.appointment_status import AppointmentStatus


class AppointmentCreate(BaseModel):
    doctor_id: int = Field(gt=0, strict=True)
    patient_id: int = Field(gt=0, strict=True)
    appointment_date: date
    appointment_time: time
    reason: StrictStr
    status: AppointmentStatus = AppointmentStatus.PENDING


class AppointmentUpdate(AppointmentCreate):
    status: AppointmentStatus


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus


class AppointmentResponse(AppointmentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
