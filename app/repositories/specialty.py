from sqlalchemy import select
from app.models import Specialty, Doctor
from app.repositories.base import Repository, as_dict

class SpecialtyRepository(Repository[Specialty]):
    model = Specialty

    def create(self, name: str, description: str) -> Specialty:
        return self._save(Specialty(name=name, description=description))

    def update(self, specialty_id: int, name: str, description: str) -> Specialty | None:
        return self._update(specialty_id, dict(name=name, description=description))

    def get_doctors(
        self,
        specialty_id: int,
        limit: int,
        offset: int,
        is_available: bool | None=None,
    ) -> list[dict[str, object]]:
        statement = select(Doctor).where(Doctor.specialty_id == specialty_id)
        if is_available is not None:
            statement = statement.where(Doctor.is_available == is_available)
        doctors = self.db.scalars(statement.order_by(Doctor.id).limit(limit).offset(offset))
        return [as_dict(doctor) for doctor in doctors]

    def has_doctors(self, specialty_id: int) -> bool:
        return self.db.scalar(select(Doctor.id).where(Doctor.specialty_id == specialty_id).limit(1)) is not None
