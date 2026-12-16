from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.models.appointment import Appointment


class AppointmentRepository:
    # Keep the database Session used by this request.
    def __init__(self, db: Session) -> None:
        self.db = db

    # Save the transaction, or undo it if saving fails.
    def _commit(self) -> None:
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # Create and save one appointment.
    def create(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> Appointment:
        appointment = Appointment(
            doctor_id=doctor_id,
            patient_id=patient_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason,
            status=status,
        )

        self.db.add(appointment)
        self._commit()
        self.db.refresh(appointment)
        return appointment

    # Find one appointment by its ID.
    def get_by_id(self, appointment_id: int) -> Appointment | None:
        return self.db.get(Appointment, appointment_id)

    # Read a page of appointment records after applying filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        status: str | None = None,
        doctor_id: int | None = None,
        patient_id: int | None = None,
    ) -> list[Appointment]:
        statement = select(Appointment)

        if status is not None:
            statement = statement.where(Appointment.status == status)

        if doctor_id is not None:
            statement = statement.where(Appointment.doctor_id == doctor_id)

        if patient_id is not None:
            statement = statement.where(Appointment.patient_id == patient_id)

        statement = statement.order_by(Appointment.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        results = self.db.scalars(statement)
        return list(results)

    # Find the appointment, change its fields, and save it.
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
        appointment = self.get_by_id(appointment_id)

        if appointment is None:
            return None

        appointment.doctor_id = doctor_id
        appointment.patient_id = patient_id
        appointment.appointment_date = appointment_date
        appointment.appointment_time = appointment_time
        appointment.reason = reason
        appointment.status = status

        self._commit()
        self.db.refresh(appointment)
        return appointment

    # Delete the record if it exists. Database rules protect related records.
    def delete(self, appointment_id: int) -> bool:
        appointment = self.get_by_id(appointment_id)

        if appointment is None:
            return False

        self.db.delete(appointment)
        self._commit()
        return True

    # Check whether the doctor or patient already has this time slot.
    def has_conflict(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        excluded_id: int = 0,
    ) -> bool:
        same_doctor = Appointment.doctor_id == doctor_id
        same_patient = Appointment.patient_id == patient_id

        statement = select(Appointment.id)
        statement = statement.where(Appointment.appointment_date == appointment_date)
        statement = statement.where(Appointment.appointment_time == appointment_time)
        statement = statement.where(or_(same_doctor, same_patient))
        statement = statement.where(Appointment.id != excluded_id)
        statement = statement.limit(1)

        appointment_id = self.db.scalar(statement)
        return appointment_id is not None

    # Change only the appointment status and save it.
    def update_status(self, appointment_id: int, status: str) -> Appointment | None:
        appointment = self.get_by_id(appointment_id)

        if appointment is None:
            return None

        appointment.status = status
        self._commit()
        self.db.refresh(appointment)
        return appointment
