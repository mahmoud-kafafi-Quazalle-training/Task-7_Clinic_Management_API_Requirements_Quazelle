from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.doctor import Doctor
from app.models.appointment import Appointment


class DoctorRepository:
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

    # Create and save one doctor.
    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor:
        doctor = Doctor(
            full_name=full_name,
            email=email,
            phone=phone,
            specialty_id=specialty_id,
            years_of_experience=years_of_experience,
            is_available=is_available,
        )

        self.db.add(doctor)
        self._commit()
        self.db.refresh(doctor)
        return doctor

    # Find one doctor by its ID.
    def get_by_id(self, doctor_id: int) -> Doctor | None:
        return self.db.get(Doctor, doctor_id)

    # Read a page of doctor records after applying filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[Doctor]:
        statement = select(Doctor)

        if is_available is not None:
            statement = statement.where(Doctor.is_available == is_available)

        statement = statement.order_by(Doctor.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        results = self.db.scalars(statement)
        return list(results)

    # Find the doctor, change its fields, and save it.
    def update(
        self,
        doctor_id: int,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor | None:
        doctor = self.get_by_id(doctor_id)

        if doctor is None:
            return None

        doctor.full_name = full_name
        doctor.email = email
        doctor.phone = phone
        doctor.specialty_id = specialty_id
        doctor.years_of_experience = years_of_experience
        doctor.is_available = is_available

        self._commit()
        self.db.refresh(doctor)
        return doctor

    # Delete the record if it exists. Database rules protect related records.
    def delete(self, doctor_id: int) -> bool:
        doctor = self.get_by_id(doctor_id)

        if doctor is None:
            return False

        self.db.delete(doctor)
        self._commit()
        return True

    # Read records linked to this doctor, with optional filtering.
    def get_appointments(
        self,
        doctor_id: int,
        limit: int,
        offset: int,
        status: str | None = None,
    ) -> list[dict[str, object]]:
        statement = select(Appointment)
        statement = statement.where(Appointment.doctor_id == doctor_id)

        if status is not None:
            statement = statement.where(Appointment.status == status)

        statement = statement.order_by(Appointment.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        records = self.db.scalars(statement)
        results = []

        for appointment in records:
            results.append({
                "id": appointment.id,
                "doctor_id": appointment.doctor_id,
                "patient_id": appointment.patient_id,
                "appointment_date": appointment.appointment_date,
                "appointment_time": appointment.appointment_time,
                "reason": appointment.reason,
                "status": appointment.status,
            })

        return results
