from sqlalchemy import select, or_
from app.models import Specialty, Doctor, Patient, Appointment
from app.repositories.base import Repository, as_dict


class SpecialtyRepository(Repository):
    model = Specialty

    def create(self, name: str, description: str):
        return self._save(Specialty(name=name, description=description))

    def update(self, specialty_id: int, name: str, description: str):
        return self._update(specialty_id, dict(name=name, description=description))

    def get_doctors(self, specialty_id, limit, offset, is_available=None):
        statement = select(Doctor).where(Doctor.specialty_id == specialty_id)
        if is_available is not None:
            statement = statement.where(Doctor.is_available == is_available)
        doctors = self.db.scalars(statement.order_by(Doctor.id).limit(limit).offset(offset))
        return [as_dict(doctor) for doctor in doctors]

    def has_doctors(self, specialty_id):
        return self.db.scalar(select(Doctor.id).where(Doctor.specialty_id == specialty_id).limit(1)) is not None
