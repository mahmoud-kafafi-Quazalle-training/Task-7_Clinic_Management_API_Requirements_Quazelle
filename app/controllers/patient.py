from app.constants.appointment_status import AppointmentStatus
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate
from app.services.patient import PatientService


class PatientController:
    # Keep the objects this class needs.
    def __init__(self, service: PatientService) -> None:
        self._service = service

    # Create one record using the given data.
    def create(self, request: PatientCreate) -> Patient:
        return self._service.create(
            request.full_name,
            request.email,
            request.phone,
            request.date_of_birth.isoformat(),
            request.gender,
        )

    # Find one record by its ID.
    def get_by_id(self, patient_id: int) -> Patient:
        return self._service.get_by_id(patient_id)

    # Read a page of records with the requested filters.
    def get_all(self, limit: int, offset: int) -> list[Patient]:
        return self._service.get_all(limit, offset)

    # Change the record using the given data.
    def update(self, patient_id: int, request: PatientUpdate) -> Patient:
        return self._service.update(
            patient_id,
            request.full_name,
            request.email,
            request.phone,
            request.date_of_birth.isoformat(),
            request.gender,
        )

    # Delete the record if the business rules allow it.
    def delete(self, patient_id: int) -> None:
        self._service.delete(patient_id)

    # Read appointments linked to this doctor or patient.
    def get_appointments(
        self,
        patient_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        return self._service.get_appointments(patient_id, limit, offset, status)

