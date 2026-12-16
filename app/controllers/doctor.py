from app.constants.appointment_status import AppointmentStatus
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorUpdate
from app.services.doctor import DoctorService


class DoctorController:
    # Keep the objects this class needs.
    def __init__(self, service: DoctorService) -> None:
        self._service = service

    # Create one record using the given data.
    def create(self, request: DoctorCreate) -> Doctor:
        return self._service.create(
            request.full_name,
            request.email,
            request.phone,
            request.specialty_id,
            request.years_of_experience,
            request.is_available,
        )

    # Find one record by its ID.
    def get_by_id(self, doctor_id: int) -> Doctor:
        return self._service.get_by_id(doctor_id)

    # Read a page of records with the requested filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[Doctor]:
        return self._service.get_all(limit, offset, is_available)

    # Change the record using the given data.
    def update(self, doctor_id: int, request: DoctorUpdate) -> Doctor:
        return self._service.update(
            doctor_id,
            request.full_name,
            request.email,
            request.phone,
            request.specialty_id,
            request.years_of_experience,
            request.is_available,
        )

    # Delete the record if the business rules allow it.
    def delete(self, doctor_id: int) -> None:
        self._service.delete(doctor_id)

    # Read appointments linked to this doctor or patient.
    def get_appointments(
        self,
        doctor_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        return self._service.get_appointments(doctor_id, limit, offset, status)

