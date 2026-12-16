from tests.database_helpers import create_test_engine
"""Behavior checks use disposable SQLite databases, never user data."""
import tempfile
import unittest
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.autogenerate import compare_metadata
from app.database import Base, get_db
from app.main import create_app
from app.models import Specialty, Doctor, Patient, Appointment
from app.repositories.specialty import SpecialtyRepository


class ClinicTests(unittest.TestCase):
    # Create a temporary database for this test.
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.url = "sqlite:///" + (Path(self.temp.name) / "test.db").as_posix()
        self.engine = create_test_engine(self.url)
        Base.metadata.create_all(self.engine)
        self.sessions = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.app = create_app()
        # Give tests a Session from the temporary database.
        def override_db():
            with self.sessions() as db:
                yield db
        self.app.dependency_overrides[get_db] = override_db
        self.client = TestClient(self.app)

    # Close resources and remove the temporary test database.
    def tearDown(self):
        self.client.close()
        self.engine.dispose()
        self.temp.cleanup()

    # Send a POST request and check the creation response.
    def post(self, path, payload):
        response = self.client.post(path, json=payload)
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    # Create sample records used by the tests.
    def fixtures(self):
        specialty = self.post("/specialties", {"name": "Cardiology", "description": "Heart"})
        doctor_data = dict(full_name="Ahmad", email="a@example.com", phone="0590000000",
                           specialty_id=specialty["id"], years_of_experience=2, is_available=False)
        doctor = self.post("/doctors", doctor_data)
        patient = self.post("/patients", dict(full_name="Ali", email="p@example.com", phone="0590000001",
                           date_of_birth="2000-01-01", gender="Male"))
        return specialty, doctor, patient, doctor_data

    # Check that crud filters relationships and conflicts.
    def test_crud_filters_relationships_and_conflicts(self):
        specialty, doctor, patient, doctor_data = self.fixtures()
        self.assertEqual(self.client.get("/doctors?is_available=true").json(), [])
        nested = f'/specialties/{specialty["id"]}/doctors'
        self.assertEqual(len(self.client.get(nested + "?is_available=false").json()), 1)
        self.assertEqual(self.client.get(nested + "?is_available=true").json(), [])
        doctor_data["is_available"] = True
        self.assertEqual(self.client.put(f'/doctors/{doctor["id"]}', json=doctor_data).status_code, 200)
        self.assertEqual(self.client.delete(f'/specialties/{specialty["id"]}').status_code, 409)
        slot = dict(doctor_id=doctor["id"], patient_id=patient["id"],
                    appointment_date="2030-01-01", appointment_time="10:00:00", reason="Checkup")
        appointment = self.post("/appointments", slot)
        self.assertEqual(self.client.post("/appointments", json=slot).status_code, 409)
        self.assertEqual(self.client.delete(f'/doctors/{doctor["id"]}').status_code, 409)
        self.assertEqual(self.client.delete(f'/patients/{patient["id"]}').status_code, 409)
        self.assertEqual(len(self.client.get(f'/patients/{patient["id"]}/appointments').json()), 1)
        self.assertEqual(len(self.client.get(f'/doctors/{doctor["id"]}/appointments').json()), 1)
        with self.sessions() as db:
            saved_doctor = db.get(Doctor, doctor["id"])
            self.assertEqual(saved_doctor.specialty.name, "Cardiology")
            self.assertEqual(saved_doctor.appointments[0].patient.full_name, "Ali")
        self.assertEqual(self.client.delete(f'/appointments/{appointment["id"]}').status_code, 204)
        for resource, row in (("doctors", doctor), ("patients", patient), ("specialties", specialty)):
            self.assertEqual(self.client.delete(f'/{resource}/{row["id"]}').status_code, 204)
            self.assertEqual(self.client.get(f'/{resource}/{row["id"]}').status_code, 404)

    # Check that persistence and rollback.
    def test_persistence_and_rollback(self):
        with self.sessions() as db:
            saved = SpecialtyRepository(db).create("Neurology", "Brain")
            saved_id = saved.id
        with self.sessions() as db:
            self.assertEqual(db.get(Specialty, saved_id).name, "Neurology")
            db.add(Doctor(full_name="Bad", email="x", phone="x", specialty_id=999,
                          years_of_experience=0, is_available=True))
            with self.assertRaises(IntegrityError):
                db.commit()
            db.rollback()
            self.assertEqual(len(list(db.scalars(select(Specialty)))), 1)
            SpecialtyRepository(db).create("Recovery", "Session still usable")

    # Check that missing reference and validation.
    def test_missing_reference_and_validation(self):
        self.assertEqual(self.client.post("/specialties", json={"name": " ", "description": ""}).status_code, 422)
        self.assertEqual(self.client.get("/doctors?limit=0").status_code, 422)
        self.assertEqual(self.client.post("/doctors", json=dict(full_name="A", email="e", phone="p",
                         specialty_id=999, years_of_experience=0, is_available=True)).status_code, 404)


    # Check that query validation is consistent across all list routes.
    def test_query_validation_is_consistent_across_all_list_routes(self):
        specialty, doctor, patient, _ = self.fixtures()
        paths = [
            "/specialties", "/doctors", "/patients", "/appointments",
            f'/specialties/{specialty["id"]}/doctors',
            f'/doctors/{doctor["id"]}/appointments',
            f'/patients/{patient["id"]}/appointments',
        ]
        for path in paths:
            for query in ("limit=0", "limit=101", "offset=-1", "limit=abc"):
                with self.subTest(path=path, query=query):
                    response = self.client.get(path + "?" + query)
                    self.assertEqual(response.status_code, 422, response.text)
            self.assertEqual(self.client.get(path + "?limit=1&offset=0").status_code, 200)
        for path in ("/specialties", "/doctors", "/patients", "/appointments",
                     "/specialties/{specialty_id}/doctors",
                     "/doctors/{doctor_id}/appointments", "/patients/{patient_id}/appointments"):
            operation = self.app.openapi()["paths"][path]["get"]
            self.assertNotIn("requestBody", operation)
            parameters = {item["name"]: item for item in operation["parameters"]}
            self.assertEqual(parameters["limit"]["schema"]["minimum"], 1)
            self.assertEqual(parameters["limit"]["schema"]["maximum"], 100)
            self.assertEqual(parameters["offset"]["schema"]["minimum"], 0)

    # Check that path ids and optional filters remain validated.
    def test_path_ids_and_optional_filters_remain_validated(self):
        for resource in ("specialties", "doctors", "patients", "appointments"):
            for invalid_id in ("0", "-1", "abc"):
                with self.subTest(resource=resource, invalid_id=invalid_id):
                    self.assertEqual(self.client.get(f"/{resource}/{invalid_id}").status_code, 422)
        for query in ("doctor_id=0", "patient_id=-1", "status=Unknown"):
            self.assertEqual(self.client.get("/appointments?" + query).status_code, 422)
        self.assertEqual(self.client.get("/doctors?is_available=Unknown").status_code, 422)


class MigrationTests(unittest.TestCase):
    # Check that upgrade no drift downgrade and reupgrade.
    def test_upgrade_no_drift_downgrade_and_reupgrade(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            engine = create_test_engine("sqlite:///" + (Path(directory) / "migration.db").as_posix())
            config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
            try:
                with patch("app.database.engine", engine):
                    command.upgrade(config, "head")
                    with engine.connect() as connection:
                        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)
                        self.assertEqual(differences, [])
                    with engine.begin() as connection:
                        connection.execute(Specialty.__table__.insert().values(name="Persist", description="Test"))
                    command.upgrade(config, "head")
                    with engine.connect() as connection:
                        self.assertEqual(connection.scalar(select(Specialty.name)), "Persist")
                    command.downgrade(config, "base")
                    command.upgrade(config, "head")
            finally:
                engine.dispose()


if __name__ == "__main__":
    unittest.main()
