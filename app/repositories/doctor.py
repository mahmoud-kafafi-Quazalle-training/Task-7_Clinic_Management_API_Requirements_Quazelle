from sqlalchemy import select, or_
from app.models import Specialty, Doctor, Patient, Appointment
from app.repositories.base import Repository, as_dict


class DoctorRepository(Repository):
    model = Doctor

    def create(self, full_name: str, email: str, phone: str, specialty_id: int, years_of_experience: int, is_available: bool):
        return self._save(Doctor(full_name=full_name, email=email, phone=phone, specialty_id=specialty_id, years_of_experience=years_of_experience, is_available=is_available))

    def update(self, doctor_id: int, full_name: str, email: str, phone: str, specialty_id: int, years_of_experience: int, is_available: bool):
        return self._update(doctor_id, dict(full_name=full_name, email=email, phone=phone, specialty_id=specialty_id, years_of_experience=years_of_experience, is_available=is_available))

    def get_all(self, limit, offset, is_available=None):
        statement = select(Doctor)
        if is_available is not None:
            statement = statement.where(Doctor.is_available == is_available)
        return self._list(statement, limit, offset)

    def get_appointments(self, doctor_id, limit, offset, status=None):
        statement = select(Appointment).where(Appointment.doctor_id == doctor_id)
        if status is not None:
            statement = statement.where(Appointment.status == status)
        appointments = self.db.scalars(statement.order_by(Appointment.id).limit(limit).offset(offset))
        return [as_dict(appointment) for appointment in appointments]
