from app.constants.appointment_status import AppointmentStatus
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate
from app.services.patient import PatientService


class PatientController:
    def __init__(self, service: PatientService) -> None:
        self._service = service

    def create(self, request: PatientCreate) -> Patient:
        return self._service.create(
            request.full_name,
            request.email,
            request.phone,
            request.date_of_birth.isoformat(),
            request.gender,
        )

    def get_by_id(self, patient_id: int) -> Patient:
        return self._service.get_by_id(patient_id)

    def get_all(self, limit: int, offset: int) -> list[Patient]:
        return self._service.get_all(limit, offset)

    def update(self, patient_id: int, request: PatientUpdate) -> Patient:
        return self._service.update(
            patient_id,
            request.full_name,
            request.email,
            request.phone,
            request.date_of_birth.isoformat(),
            request.gender,
        )

    def delete(self, patient_id: int) -> None:
        self._service.delete(patient_id)

    def get_appointments(
        self,
        patient_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        return self._service.get_appointments(patient_id, limit, offset, status)

