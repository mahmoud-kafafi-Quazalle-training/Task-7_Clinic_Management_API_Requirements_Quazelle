from sqlalchemy.exc import IntegrityError
from app.models.specialty import Specialty
from app.repositories.specialty import SpecialtyRepository


from app.exceptions import NotFoundError, InvalidInputError, ConflictError


class SpecialtyService:
    # Keep the objects this class needs.
    def __init__(self, repository: SpecialtyRepository) -> None:
        self._repository = repository

    # Remove extra spaces and reject an empty name.
    def _validate_name(self, name: str) -> str:
        name = name.strip()
        if not name:
            raise InvalidInputError("Specialty name cannot be empty.")
        return name

    # Create one record using the given data.
    def create(self, name: str, description: str) -> Specialty:
        return self._repository.create(self._validate_name(name), description)

    # Find one record by its ID.
    def get_by_id(self, specialty_id: int) -> Specialty:
        specialty = self._repository.get_by_id(specialty_id)
        if specialty is None:
            raise NotFoundError("Specialty not found.")
        return specialty

    # Read a page of records with the requested filters.
    def get_all(self, limit: int, offset: int) -> list[Specialty]:
        return self._repository.get_all(limit, offset)

    # Change the record using the given data.
    def update(
        self,
        specialty_id: int,
        name: str,
        description: str,
    ) -> Specialty:
        self.get_by_id(specialty_id)
        specialty = self._repository.update(specialty_id, self._validate_name(name), description)
        if specialty is None:
            raise NotFoundError("Specialty not found.")
        return specialty

    # Delete the record if the business rules allow it.
    def delete(self, specialty_id: int) -> None:
        self.get_by_id(specialty_id)
        if self._repository.has_doctors(specialty_id):
            raise ConflictError("Cannot delete a specialty with linked doctors.")
        try:
            deleted = self._repository.delete(specialty_id)
        except IntegrityError as error:
            raise ConflictError("Cannot delete a specialty with linked doctors.") from error
        if not deleted:
            raise NotFoundError("Specialty not found.")

    # Read the doctors linked to this specialty.
    def get_doctors(
        self,
        specialty_id: int,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[dict[str, object]]:
        self.get_by_id(specialty_id)
        return self._repository.get_doctors(specialty_id, limit, offset, is_available)
