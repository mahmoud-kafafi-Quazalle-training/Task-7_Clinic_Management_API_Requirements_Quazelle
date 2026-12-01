from app.models.specialty import Specialty
from app.repositories.specialty import SpecialtyRepository


class BlankSpecialtyNameError(ValueError):
    pass


class SpecialtyService:
    def __init__(self, repository: SpecialtyRepository) -> None:
        self.repository = repository

    def create(self, name: str, description: str) -> Specialty:
        name = name.strip()
        if not name:
            raise BlankSpecialtyNameError("Name must contain a non-whitespace character.")
        return self.repository.create(name, description)
