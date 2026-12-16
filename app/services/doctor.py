from app.constants.appointment_status import AppointmentStatus
from sqlalchemy.exc import IntegrityError
from app.exceptions import NotFoundError, InvalidInputError, ConflictError
from app.models.doctor import Doctor
from app.repositories.doctor import DoctorRepository
from app.repositories.specialty import SpecialtyRepository


class DoctorService:
    # Keep the objects this class needs.
    def __init__(
        self,
        repository: DoctorRepository,
        specialty_repository: SpecialtyRepository,
    ) -> None:
        self._repository = repository
        self._specialty_repository = specialty_repository

    # Check the name and make sure the specialty exists.
    def _validate(self, full_name: str, specialty_id: int) -> str:
        full_name = full_name.strip()
        if not full_name:
            raise InvalidInputError("Doctor full name cannot be empty.")
        if self._specialty_repository.get_by_id(specialty_id) is None:
            raise NotFoundError("Specialty not found.")
        return full_name

    # Create one record using the given data.
    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor:
        full_name = self._validate(full_name, specialty_id)
        try:
            return self._repository.create(
                full_name,
                email,
                phone,
                specialty_id,
                years_of_experience,
                is_available,
            )
        except IntegrityError as error:
            raise ConflictError("Doctor specialty is no longer available.") from error

    # Find one record by its ID.
    def get_by_id(self, doctor_id: int) -> Doctor:
        doctor = self._repository.get_by_id(doctor_id)
        if doctor is None:
            raise NotFoundError("Doctor not found.")
        return doctor

    # Read a page of records with the requested filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[Doctor]:
        return self._repository.get_all(limit, offset, is_available)

    # Change the record using the given data.
    def update(
        self,
        doctor_id: int,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor:
        self.get_by_id(doctor_id)
        full_name = self._validate(full_name, specialty_id)
        try:
            doctor = self._repository.update(
                doctor_id,
                full_name,
                email,
                phone,
                specialty_id,
                years_of_experience,
                is_available,
            )
        except IntegrityError as error:
            raise ConflictError("Doctor specialty is no longer available.") from error
        if doctor is None:
            raise NotFoundError("Doctor not found.")
        return doctor

    # Delete the record if the business rules allow it.
    def delete(self, doctor_id: int) -> None:
        self.get_by_id(doctor_id)
        if self._repository.get_appointments(doctor_id, 1, 0):
            raise ConflictError("Cannot delete a doctor with appointments.")
        try:
            deleted = self._repository.delete(doctor_id)
        except IntegrityError as error:
            raise ConflictError("Cannot delete a doctor with appointments.") from error
        if not deleted:
            raise NotFoundError("Doctor not found.")

    # Read appointments linked to this doctor or patient.
    def get_appointments(
        self,
        doctor_id: int,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
    ) -> list[dict[str, object]]:
        self.get_by_id(doctor_id)
        status_value = None
        if status is not None:
            status_value = status.value
        return self._repository.get_appointments(doctor_id, limit, offset, status_value)
