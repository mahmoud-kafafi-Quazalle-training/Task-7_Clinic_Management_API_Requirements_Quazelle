from app.constants.appointment_status import AppointmentStatus
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentStatusUpdate,
)
from app.services.appointment import AppointmentService


class AppointmentController:
    # Keep the objects this class needs.
    def __init__(self, service: AppointmentService) -> None:
        self._service = service

    # Create one record using the given data.
    def create(self, request: AppointmentCreate) -> Appointment:
        return self._service.create(
            request.doctor_id,
            request.patient_id,
            request.appointment_date,
            request.appointment_time,
            request.reason,
            request.status,
        )

    # Find one record by its ID.
    def get_by_id(self, appointment_id: int) -> Appointment:
        return self._service.get_by_id(appointment_id)

    # Read a page of records with the requested filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
        doctor_id: int | None = None,
        patient_id: int | None = None,
    ) -> list[Appointment]:
        return self._service.get_all(limit, offset, status, doctor_id, patient_id)

    # Change the record using the given data.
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

    # Change only the appointment status.
    def update_status(self, appointment_id: int, request: AppointmentStatusUpdate) -> Appointment:
        return self._service.update_status(appointment_id, request.status)

    # Delete the record if the business rules allow it.
    def delete(self, appointment_id: int) -> None:
        self._service.delete(appointment_id)
