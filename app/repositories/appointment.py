from sqlalchemy import select, or_
from app.models import Specialty, Doctor, Patient, Appointment
from app.repositories.base import Repository, as_dict


class AppointmentRepository(Repository):
    model = Appointment

    def create(self, doctor_id: int, patient_id: int, appointment_date: str, appointment_time: str, reason: str, status: str):
        return self._save(Appointment(doctor_id=doctor_id, patient_id=patient_id, appointment_date=appointment_date, appointment_time=appointment_time, reason=reason, status=status))

    def update(self, appointment_id: int, doctor_id: int, patient_id: int, appointment_date: str, appointment_time: str, reason: str, status: str):
        return self._update(appointment_id, dict(doctor_id=doctor_id, patient_id=patient_id, appointment_date=appointment_date, appointment_time=appointment_time, reason=reason, status=status))

    def get_all(self, limit, offset, status=None, doctor_id=None, patient_id=None):
        statement = select(Appointment)
        for field, value in (("status", status), ("doctor_id", doctor_id), ("patient_id", patient_id)):
            if value is not None:
                statement = statement.where(getattr(Appointment, field) == value)
        return self._list(statement, limit, offset)

    def has_conflict(self, doctor_id, patient_id, appointment_date, appointment_time, excluded_id=0):
        statement = select(Appointment.id).where(
            Appointment.appointment_date == appointment_date,
            Appointment.appointment_time == appointment_time,
            or_(Appointment.doctor_id == doctor_id, Appointment.patient_id == patient_id),
            Appointment.id != excluded_id,
        ).limit(1)
        return self.db.scalar(statement) is not None

    def update_status(self, appointment_id, status):
        return self._update(appointment_id, {"status": status})
