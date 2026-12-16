from app.constants.appointment_status import AppointmentStatus
from sqlalchemy.exc import IntegrityError
from app.exceptions import NotFoundError, InvalidInputError, ConflictError
from app.models.patient import Patient
from app.repositories.patient import PatientRepository


class PatientService:
    # Keep the objects this class needs.
    def __init__(self, repository: PatientRepository) -> None:
        self._repository = repository

    # Remove extra spaces and reject an empty name.
    def _validate_name(self, full_name: str) -> str:
        full_name = full_name.strip()
        if not full_name:
            raise InvalidInputError("Patient full name cannot be empty.")
        return full_name

    # Create one record using the given data.
    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient:
        return self._repository.create(
            self._validate_name(full_name),
            email,
            phone,
            date_of_birth,
            gender,
        )

    # Find one record by its ID.
    def get_by_id(self, patient_id: int) -> Patient:
        patient = self._repository.get_by_id(patient_id)
        if patient is None:
            raise NotFoundError("Patient not found.")
        return patient

    # Read a page of records with the requested filters.
    def get_all(self, limit: int, offset: int) -> list[Patient]:
        return self._repository.get_all(limit, offset)

    # Change the record using the given data.
    def update(
        self,
        patient_id: int,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient:
        self.get_by_id(patient_id)
        patient = self._repository.update(
            patient_id,
            self._validate_name(full_name),
            email,
            phone,
            date_of_birth,
            gender,
        )
        if patient is None:
            raise NotFoundError("Patient not found.")
        return patient

    # Delete the record if the business rules allow it.
    def delete(self, patient_id: int) -> None:
        self.get_by_id(patient_id)
        if self._repository.get_appointments(patient_id, 1, 0):
            raise ConflictError("Cannot delete a patient with appointments.")
        try:
            deleted = self._repository.delete(patient_id)
        except IntegrityError as error:
            raise ConflictError("Cannot delete a patient with appointments.") from error
        if not deleted:
            raise NotFoundError("Patient not found.")

    # Read appointments linked to this doctor or patient.
    def get_appointments(
        self,
        patient_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        self.get_by_id(patient_id)
        status_value = None
        if status is not None:
            status_value = status.value
        return self._repository.get_appointments(patient_id, limit, offset, status_value)
