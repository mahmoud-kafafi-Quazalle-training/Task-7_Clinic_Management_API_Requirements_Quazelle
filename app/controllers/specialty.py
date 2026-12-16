from app.models.specialty import Specialty
from app.schemas.specialty import SpecialtyCreate, SpecialtyUpdate
from app.services.specialty import SpecialtyService


class SpecialtyController:
    def __init__(self, service: SpecialtyService) -> None:
        self._service = service

    def create(self, request: SpecialtyCreate) -> Specialty:
        return self._service.create(request.name, request.description)

    def get_by_id(self, specialty_id: int) -> Specialty:
        return self._service.get_by_id(specialty_id)

    def get_all(self, limit: int, offset: int) -> list[Specialty]:
        return self._service.get_all(limit, offset)

    def update(self, specialty_id: int, request: SpecialtyUpdate) -> Specialty:
        return self._service.update(specialty_id, request.name, request.description)

    def delete(self, specialty_id: int) -> None:
        self._service.delete(specialty_id)

    def get_doctors(
        self,
        specialty_id: int,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[dict[str, object]]:
        return self._service.get_doctors(specialty_id, limit, offset, is_available)

