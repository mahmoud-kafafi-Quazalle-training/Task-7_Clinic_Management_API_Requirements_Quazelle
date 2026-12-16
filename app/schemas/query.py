"""Shared query validation. Public query names and defaults stay unchanged."""
from pydantic import BaseModel, Field
from app.constants.appointment_status import AppointmentStatus


class PaginationQuery(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class DoctorQuery(PaginationQuery):
    is_available: bool | None = None


class RelatedAppointmentQuery(PaginationQuery):
    status: AppointmentStatus | None = None


class AppointmentQuery(RelatedAppointmentQuery):
    doctor_id: int | None = Field(default=None, gt=0)
    patient_id: int | None = Field(default=None, gt=0)
