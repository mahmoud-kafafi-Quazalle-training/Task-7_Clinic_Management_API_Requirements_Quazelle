from sqlalchemy import select, or_
from app.models import Appointment
from app.repositories.base import Repository

class AppointmentRepository(Repository[Appointment]):
    model = Appointment

    def create(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> Appointment:
        return self._save(Appointment(doctor_id=doctor_id, patient_id=patient_id, appointment_date=appointment_date, appointment_time=appointment_time, reason=reason, status=status))

    def update(
        self,
        appointment_id: int,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> Appointment | None:
        return self._update(appointment_id, dict(doctor_id=doctor_id, patient_id=patient_id, appointment_date=appointment_date, appointment_time=appointment_time, reason=reason, status=status))

    def get_all(
        self,
        limit: int,
        offset: int,
        status: str | None=None,
        doctor_id: int | None=None,
        patient_id: int | None=None,
    ) -> list[Appointment]:
        statement = select(Appointment)
        for field, value in (('status', status), ('doctor_id', doctor_id), ('patient_id', patient_id)):
            if value is not None:
                statement = statement.where(getattr(Appointment, field) == value)
        return self._list(statement, limit, offset)

    def has_conflict(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        excluded_id: int=0,
    ) -> bool:
        statement = select(Appointment.id).where(Appointment.appointment_date == appointment_date, Appointment.appointment_time == appointment_time, or_(Appointment.doctor_id == doctor_id, Appointment.patient_id == patient_id), Appointment.id != excluded_id).limit(1)
        return self.db.scalar(statement) is not None

    def update_status(self, appointment_id: int, status: str) -> Appointment | None:
        return self._update(appointment_id, {'status': status})
