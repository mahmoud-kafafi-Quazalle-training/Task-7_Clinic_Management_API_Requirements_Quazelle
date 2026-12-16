from tests.database_helpers import create_test_engine
import tempfile
import unittest
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from app.dependencies import (get_specialty_controller, get_doctor_controller,
                              get_patient_controller, get_appointment_controller)

from app import database
from app.exceptions import NotFoundError
from app.main import create_app
from app.schemas.doctor import DoctorCreate
from app.schemas.specialty import SpecialtyCreate


class DoctorFilterTests(unittest.TestCase):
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
        self.first_specialty = self.specialties.create(
            SpecialtyCreate(name="First specialty", description="Test fixture")
        )
        self.second_specialty = self.specialties.create(
            SpecialtyCreate(name="Second specialty", description="Test fixture")
        )
        self.available_doctor = self.create_doctor(self.first_specialty.id, True)
        self.unavailable_doctor = self.create_doctor(self.first_specialty.id, False)
        self.other_doctor = self.create_doctor(self.second_specialty.id, True)

    # Pass the new record data to the controller.
    def create_doctor(self, specialty_id, is_available):
        return self.doctors.create(
            DoctorCreate(
                full_name="Test Doctor",
                email="doctor@example.com",
                phone="0000000000",
                specialty_id=specialty_id,
                years_of_experience=1,
                is_available=is_available,
            )
        )

    # Check that no filter returns available and unavailable doctors.
    def test_no_filter_returns_available_and_unavailable_doctors(self):
        result = self.doctors.get_all(10, 0)
        self.assertEqual(
            [doctor.id for doctor in result],
            [self.available_doctor.id, self.unavailable_doctor.id, self.other_doctor.id],
        )

    # Check that true filter returns only available doctors.
    def test_true_filter_returns_only_available_doctors(self):
        result = self.doctors.get_all(10, 0, True)
        self.assertEqual(
            [doctor.id for doctor in result],
            [self.available_doctor.id, self.other_doctor.id],
        )

    # Check that false filter is not treated as an absent filter.
    def test_false_filter_is_not_treated_as_an_absent_filter(self):
        result = self.doctors.get_all(10, 0, False)
        self.assertEqual([doctor.id for doctor in result], [self.unavailable_doctor.id])

    # Check that pagination applies after availability filter.
    def test_pagination_applies_after_availability_filter(self):
        result = self.doctors.get_all(1, 1, True)
        self.assertEqual([doctor.id for doctor in result], [self.other_doctor.id])
        self.assertEqual(self.doctors.get_all(1, 2, True), [])

    # Check that nested resource returns only its specialty doctors.
    def test_nested_resource_returns_only_its_specialty_doctors(self):
        result = self.specialties.get_doctors(self.first_specialty.id, 10, 0)
        self.assertEqual(
            [doctor["id"] for doctor in result],
            [self.available_doctor.id, self.unavailable_doctor.id],
        )
        result = self.specialties.get_doctors(self.second_specialty.id, 10, 0)
        self.assertEqual([doctor["id"] for doctor in result], [self.other_doctor.id])

    # Check that nested availability filter preserves specialty scope.
    def test_nested_availability_filter_preserves_specialty_scope(self):
        for available, expected in (
            (True, self.available_doctor.id),
            (False, self.unavailable_doctor.id),
        ):
            with self.subTest(is_available=available):
                result = self.specialties.get_doctors(self.first_specialty.id, 10, 0, available)
                self.assertEqual([doctor["id"] for doctor in result], [expected])
        self.assertEqual(self.specialties.get_doctors(self.second_specialty.id, 10, 0, False), [])

    # Check that nested pagination applies after filtering.
    def test_nested_pagination_applies_after_filtering(self):
        result = self.specialties.get_doctors(self.first_specialty.id, 1, 0, False)
        self.assertEqual([doctor["id"] for doctor in result], [self.unavailable_doctor.id])
        self.assertEqual(self.specialties.get_doctors(self.first_specialty.id, 1, 1, False), [])

    # Check that nested resource checks parent exists.
    def test_nested_resource_checks_parent_exists(self):
        with self.assertRaises(NotFoundError):
            self.specialties.get_doctors(self.second_specialty.id + 1, 10, 0, True)

    # Check that routes document filter and nested resource.
    def test_routes_document_filter_and_nested_resource(self):
        paths = self.app.openapi()["paths"]
        parameters = paths["/doctors"]["get"]["parameters"]
        availability = next(item for item in parameters if item["name"] == "is_available")
        self.assertEqual(availability["in"], "query")
        self.assertFalse(availability["required"])
        nested = paths["/specialties/{specialty_id}/doctors"]["get"]["parameters"]
        availability = next(item for item in nested if item["name"] == "is_available")
        self.assertEqual(availability["in"], "query")
        self.assertFalse(availability["required"])
        self.assertNotIn("/doctors/{specialty_id}", paths)


if __name__ == "__main__":
    unittest.main()
