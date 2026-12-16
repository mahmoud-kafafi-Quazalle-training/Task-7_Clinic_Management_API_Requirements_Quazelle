from app.constants.appointment_status import AppointmentStatus
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentStatusUpdate,
)
from app.services.appointment import AppointmentService


class AppointmentController:
    def __init__(self, service: AppointmentService) -> None:
        self._service = service

    def create(self, request: AppointmentCreate) -> Appointment:
        return self._service.create(
            request.doctor_id,
            request.patient_id,
            request.appointment_date,
            request.appointment_time,
            request.reason,
            request.status,
        )

    def get_by_id(self, appointment_id: int) -> Appointment:
        return self._service.get_by_id(appointment_id)

    def get_all(
        self,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
        doctor_id: int | None = None,
        patient_id: int | None = None,
    ) -> list[Appointment]:
        return self._service.get_all(limit, offset, status, doctor_id, patient_id)

    def update(self, appointment_id: int, request: AppointmentUpdate) -> Appointment:
        return self._service.update(
            appointment_id,
            request.doctor_id,
            request.patient_id,
            request.appointment_date,
            request.appointment_time,
            request.reason,
            request.status,
        )

    def update_status(self, appointment_id: int, request: AppointmentStatusUpdate) -> Appointment:
        return self._service.update_status(appointment_id, request.status)

    def delete(self, appointment_id: int) -> None:
        self._service.delete(appointment_id)
