from app.constants.appointment_status import AppointmentStatus
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorUpdate
from app.services.doctor import DoctorService


class DoctorController:
    def __init__(self, service: DoctorService) -> None:
        self._service = service

    def create(self, request: DoctorCreate) -> Doctor:
        return self._service.create(
            request.full_name,
            request.email,
            request.phone,
            request.specialty_id,
            request.years_of_experience,
            request.is_available,
        )

    def get_by_id(self, doctor_id: int) -> Doctor:
        return self._service.get_by_id(doctor_id)

    def get_all(
        self,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[Doctor]:
        return self._service.get_all(limit, offset, is_available)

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

    def delete(self, doctor_id: int) -> None:
        self._service.delete(doctor_id)

    def get_appointments(
        self,
        doctor_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        return self._service.get_appointments(doctor_id, limit, offset, status)

