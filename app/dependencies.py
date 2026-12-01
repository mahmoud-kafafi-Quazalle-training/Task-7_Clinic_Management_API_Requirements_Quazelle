from app.controllers.specialty import SpecialtyController
from app.repositories.specialty import SpecialtyRepository
from app.services.specialty import SpecialtyService


def get_specialty_controller() -> SpecialtyController:
    # Build the chain explicitly so each class receives the object it calls.
    repository = SpecialtyRepository()
    service = SpecialtyService(repository)
    return SpecialtyController(service)
