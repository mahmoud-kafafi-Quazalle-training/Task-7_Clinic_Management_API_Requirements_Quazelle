from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.patient import Patient
from app.models.appointment import Appointment


class PatientRepository:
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

    # Create and save one patient.
    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient:
        patient = Patient(
            full_name=full_name,
            email=email,
            phone=phone,
            date_of_birth=date_of_birth,
            gender=gender,
        )

        self.db.add(patient)
        self._commit()
        self.db.refresh(patient)
        return patient

    # Find one patient by its ID.
    def get_by_id(self, patient_id: int) -> Patient | None:
        return self.db.get(Patient, patient_id)

    # Read a page of patient records after applying filters.
    def get_all(
        self,
        limit: int,
        offset: int,
    ) -> list[Patient]:
        statement = select(Patient)

        statement = statement.order_by(Patient.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        results = self.db.scalars(statement)
        return list(results)

    # Find the patient, change its fields, and save it.
    def update(
        self,
        patient_id: int,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient | None:
        patient = self.get_by_id(patient_id)

        if patient is None:
            return None

        patient.full_name = full_name
        patient.email = email
        patient.phone = phone
        patient.date_of_birth = date_of_birth
        patient.gender = gender

        self._commit()
        self.db.refresh(patient)
        return patient

    # Delete the record if it exists. Database rules protect related records.
    def delete(self, patient_id: int) -> bool:
        patient = self.get_by_id(patient_id)

        if patient is None:
            return False

        self.db.delete(patient)
        self._commit()
        return True

    # Read records linked to this patient, with optional filtering.
    def get_appointments(
        self,
        patient_id: int,
        limit: int,
        offset: int,
        status: str | None = None,
    ) -> list[dict[str, object]]:
        statement = select(Appointment)
        statement = statement.where(Appointment.patient_id == patient_id)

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
