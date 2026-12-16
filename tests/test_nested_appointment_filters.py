from tests.database_helpers import create_test_engine
import tempfile
import unittest
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from app.dependencies import (get_specialty_controller, get_doctor_controller,
                              get_patient_controller, get_appointment_controller)

from app import database
from app.constants.appointment_status import AppointmentStatus
from app.exceptions import NotFoundError
from app.main import create_app
from app.schemas.appointment import AppointmentCreate
from app.schemas.doctor import DoctorCreate
from app.schemas.patient import PatientCreate
from app.schemas.specialty import SpecialtyCreate


class NestedAppointmentFilterTests(unittest.TestCase):
    # Create a temporary database for this test.
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        engine = create_test_engine("sqlite:///" + (Path(directory.name) / "clinic.sqlite3").as_posix())
        self.addCleanup(engine.dispose)
        database.Base.metadata.create_all(engine)
        db = sessionmaker(bind=engine, expire_on_commit=False)()
        self.addCleanup(db.close)
        self.app = create_app()
        self.specialties = get_specialty_controller(db)
        self.doctors = get_doctor_controller(db)
        self.patients = get_patient_controller(db)
        self.appointments = get_appointment_controller(db)
        specialty = self.specialties.create(
            SpecialtyCreate(name="Test specialty", description="Fixture")
        )
        self.first_doctor, self.second_doctor, self.empty_doctor = [
            self.doctors.create(DoctorCreate(
                full_name=name, email="doctor@example.com", phone="0000000000",
                specialty_id=specialty.id, years_of_experience=1, is_available=True,
            )) for name in ("First doctor", "Second doctor", "Empty doctor")
        ]
        self.first_patient, self.second_patient, self.empty_patient = [
            self.patients.create(PatientCreate(
                full_name=name, email="patient@example.com", phone="0000000000",
                date_of_birth="2000-01-01", gender="Male",
            )) for name in ("First patient", "Second patient", "Empty patient")
        ]
        self.pending_first = self.book(self.first_doctor, self.first_patient, "09:00", "Pending")
        self.confirmed = self.book(self.first_doctor, self.first_patient, "10:00", "Confirmed")
        self.pending_other_doctor = self.book(self.second_doctor, self.first_patient, "11:00", "Pending")
        self.pending_other_patient = self.book(self.first_doctor, self.second_patient, "12:00", "Pending")

    # Create one appointment for a test.
    def book(self, doctor, patient, time, status):
        return self.appointments.create(AppointmentCreate(
            doctor_id=doctor.id, patient_id=patient.id,
            appointment_date="2030-01-01", appointment_time=time,
            reason="Test fixture", status=status,
        ))

    # Check that doctor filter keeps only its appointments.
    def test_doctor_filter_keeps_only_its_appointments(self):
        rows = self.doctors.get_appointments(self.first_doctor.id, 10, 0, AppointmentStatus.PENDING)
        self.assertEqual([row["id"] for row in rows], [self.pending_first.id, self.pending_other_patient.id])

    # Check that patient filter keeps only its appointments.
    def test_patient_filter_keeps_only_its_appointments(self):
        rows = self.patients.get_appointments(self.first_patient.id, 10, 0, AppointmentStatus.PENDING)
        self.assertEqual([row["id"] for row in rows], [self.pending_first.id, self.pending_other_doctor.id])

    # Check that omitting status preserves all related statuses.
    def test_omitting_status_preserves_all_related_statuses(self):
        for controller, parent, expected in (
            (self.doctors, self.first_doctor, [self.pending_first.id, self.confirmed.id, self.pending_other_patient.id]),
            (self.patients, self.first_patient, [self.pending_first.id, self.confirmed.id, self.pending_other_doctor.id]),
        ):
            with self.subTest(controller=type(controller).__name__):
                rows = controller.get_appointments(parent.id, 10, 0)
                self.assertEqual([row["id"] for row in rows], expected)

    # Check that pagination applies after status filter.
    def test_pagination_applies_after_status_filter(self):
        for controller, parent, expected in (
            (self.doctors, self.first_doctor, self.pending_other_patient.id),
            (self.patients, self.first_patient, self.pending_other_doctor.id),
        ):
            with self.subTest(controller=type(controller).__name__):
                rows = controller.get_appointments(parent.id, 1, 1, AppointmentStatus.PENDING)
                self.assertEqual([row["id"] for row in rows], [expected])
                self.assertEqual(controller.get_appointments(parent.id, 1, 2, AppointmentStatus.PENDING), [])

    # Check that no matching status or no appointments returns empty list.
    def test_no_matching_status_or_no_appointments_returns_empty_list(self):
        for controller, parent, empty_parent in (
            (self.doctors, self.first_doctor, self.empty_doctor),
            (self.patients, self.first_patient, self.empty_patient),
        ):
            with self.subTest(controller=type(controller).__name__):
                self.assertEqual(controller.get_appointments(parent.id, 10, 0, AppointmentStatus.CANCELLED), [])
                self.assertEqual(controller.get_appointments(empty_parent.id, 10, 0, AppointmentStatus.PENDING), [])

    # Check that filter still checks missing parent.
    def test_filter_still_checks_missing_parent(self):
        for controller in (self.doctors, self.patients):
            with self.subTest(controller=type(controller).__name__):
                with self.assertRaises(NotFoundError):
                    controller.get_appointments(999, 10, 0, AppointmentStatus.PENDING)

    # Check that both routes document optional enum query.
    def test_both_routes_document_optional_enum_query(self):
        schema = self.app.openapi()
        for path in ("/doctors/{doctor_id}/appointments", "/patients/{patient_id}/appointments"):
            with self.subTest(path=path):
                parameters = schema["paths"][path]["get"]["parameters"]
                status = next(item for item in parameters if item["name"] == "status")
                self.assertEqual(status["in"], "query")
                self.assertFalse(status["required"])
                self.assertIn({"$ref": "#/components/schemas/AppointmentStatus"}, status["schema"]["anyOf"])
        self.assertEqual(schema["components"]["schemas"]["AppointmentStatus"]["enum"],
                         ["Pending", "Confirmed", "Completed", "Cancelled"])


if __name__ == "__main__":
    unittest.main()
