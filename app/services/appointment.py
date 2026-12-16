from sqlalchemy.exc import IntegrityError
from datetime import date, time
from app.constants.appointment_status import AppointmentStatus
from app.exceptions import NotFoundError, InvalidInputError, ConflictError
from app.models.appointment import Appointment
from app.repositories.appointment import AppointmentRepository
from app.repositories.doctor import DoctorRepository
from app.repositories.patient import PatientRepository


class AppointmentService:
    # Keep the objects this class needs.
    def __init__(
        self,
        repository: AppointmentRepository,
        doctor_repository: DoctorRepository,
        patient_repository: PatientRepository,
    ) -> None:
        self._repository = repository
        self._doctor_repository = doctor_repository
        self._patient_repository = patient_repository

    # Make sure the doctor and patient exist.
    def _validate_references(self, doctor_id: int, patient_id: int) -> None:
        if self._doctor_repository.get_by_id(doctor_id) is None:
            raise NotFoundError("Doctor not found.")
        if self._patient_repository.get_by_id(patient_id) is None:
            raise NotFoundError("Patient not found.")

    # Convert the date and local time to a consistent text format.
    def _normalize_slot(self, appointment_date: date, appointment_time: time) -> tuple[str, str]:
        # One local clinic clock; timezone offsets are not mixed into slot comparisons.
        if appointment_time.tzinfo is not None:
            raise InvalidInputError("Use local clinic time without a timezone offset.")
        appointment_day = appointment_date.isoformat()
        appointment_clock = appointment_time.isoformat(timespec="microseconds")
        return appointment_day, appointment_clock

    # Reject a time slot that is already booked.
    def _validate_slot(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_day: str,
        appointment_clock: str,
        excluded_id: int = 0,
    ) -> None:
        if self._repository.has_conflict(
            doctor_id,
            patient_id,
            appointment_day,
            appointment_clock,
            excluded_id,
        ):
            raise ConflictError("Doctor or patient already has an appointment at this date and time.")

    # Create one record using the given data.
    def create(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: date,
        appointment_time: time,
        reason: str,
        status: AppointmentStatus,
    ) -> Appointment:
        self._validate_references(doctor_id, patient_id)
        appointment_day, appointment_clock = self._normalize_slot(appointment_date, appointment_time)
        self._validate_slot(doctor_id, patient_id, appointment_day, appointment_clock)
        try:
            return self._repository.create(
                doctor_id,
                patient_id,
                appointment_day,
                appointment_clock,
                reason,
                status.value,
            )
        except IntegrityError as error:
            # UNIQUE and foreign keys also protect against concurrent changes.
            raise ConflictError("Appointment conflicts with an existing slot or changed reference.") from error

    # Find one record by its ID.
    def get_by_id(self, appointment_id: int) -> Appointment:
        appointment = self._repository.get_by_id(appointment_id)
        if appointment is None:
            raise NotFoundError("Appointment not found.")
        return appointment

    # Read a page of records with the requested filters.
    def get_all(
        self,
        limit: int,
        offset: int,
        status: AppointmentStatus | None = None,
        doctor_id: int | None = None,
        patient_id: int | None = None,
    ) -> list[Appointment]:
        status_value = None
        if status is not None:
            status_value = status.value
        return self._repository.get_all(limit, offset, status_value, doctor_id, patient_id)

    # Change the record using the given data.
    def update(
        self,
        appointment_id: int,
        doctor_id: int,
        patient_id: int,
        appointment_date: date,
        appointment_time: time,
        reason: str,
        status: AppointmentStatus,
    ) -> Appointment:
        self.get_by_id(appointment_id)
        self._validate_references(doctor_id, patient_id)
        appointment_day, appointment_clock = self._normalize_slot(appointment_date, appointment_time)
        self._validate_slot(
            doctor_id,
            patient_id,
            appointment_day,
            appointment_clock,
            appointment_id,
        )
        try:
            appointment = self._repository.update(
                appointment_id,
                doctor_id,
                patient_id,
                appointment_day,
                appointment_clock,
                reason,
                status.value,
            )
        except IntegrityError as error:
            raise ConflictError("Appointment conflicts with an existing slot or changed reference.") from error
        if appointment is None:
            raise NotFoundError("Appointment not found.")
        return appointment

    # Change only the appointment status.
    def update_status(self, appointment_id: int, status: AppointmentStatus) -> Appointment:
        self.get_by_id(appointment_id)
        appointment = self._repository.update_status(appointment_id, status.value)
        if appointment is None:
            raise NotFoundError("Appointment not found.")
        return appointment

    # Delete the record if the business rules allow it.
    def delete(self, appointment_id: int) -> None:
        self.get_by_id(appointment_id)
        if not self._repository.delete(appointment_id):
            raise NotFoundError("Appointment not found.")
