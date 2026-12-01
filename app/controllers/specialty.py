from app.models.specialty import Specialty
from app.schemas.specialty import SpecialtyCreate
from app.services.specialty import SpecialtyService


class SpecialtyController:
    def __init__(self, service: SpecialtyService) -> None:
        self.service = service

    def create(self, request: SpecialtyCreate) -> Specialty:
        return self.service.create(request.name, request.description)
