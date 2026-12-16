from sqlalchemy import select
from app.models import Patient, Appointment
from app.repositories.base import Repository, as_dict

class PatientRepository(Repository[Patient]):
    model = Patient

    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient:
        return self._save(Patient(full_name=full_name, email=email, phone=phone, date_of_birth=date_of_birth, gender=gender))

    def update(
        self,
        patient_id: int,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient | None:
        return self._update(patient_id, dict(full_name=full_name, email=email, phone=phone, date_of_birth=date_of_birth, gender=gender))

    def get_appointments(
        self,
        patient_id: int,
        limit: int,
        offset: int,
        status: str | None=None,
    ) -> list[dict[str, object]]:
        statement = select(Appointment).where(Appointment.patient_id == patient_id)
        if status is not None:
            statement = statement.where(Appointment.status == status)
        appointments = self.db.scalars(statement.order_by(Appointment.id).limit(limit).offset(offset))
        return [as_dict(appointment) for appointment in appointments]
