from sqlalchemy import select, or_
from app.models import Specialty, Doctor, Patient, Appointment
from app.repositories.base import Repository, as_dict


class PatientRepository(Repository):
    model = Patient

    def create(self, full_name: str, email: str, phone: str, date_of_birth: str, gender: str):
        return self._save(Patient(full_name=full_name, email=email, phone=phone, date_of_birth=date_of_birth, gender=gender))

    def update(self, patient_id: int, full_name: str, email: str, phone: str, date_of_birth: str, gender: str):
        return self._update(patient_id, dict(full_name=full_name, email=email, phone=phone, date_of_birth=date_of_birth, gender=gender))

    def get_appointments(self, patient_id, limit, offset, status=None):
        statement = select(Appointment).where(Appointment.patient_id == patient_id)
        if status is not None:
            statement = statement.where(Appointment.status == status)
        appointments = self.db.scalars(statement.order_by(Appointment.id).limit(limit).offset(offset))
        return [as_dict(appointment) for appointment in appointments]
