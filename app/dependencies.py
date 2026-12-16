"""FastAPI builds request-scoped layers around the same database Session."""
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.controllers.specialty import SpecialtyController
from app.services.specialty import SpecialtyService
from app.repositories.specialty import SpecialtyRepository
from app.controllers.doctor import DoctorController
from app.services.doctor import DoctorService
from app.repositories.doctor import DoctorRepository
from app.controllers.patient import PatientController
from app.services.patient import PatientService
from app.repositories.patient import PatientRepository
from app.controllers.appointment import AppointmentController
from app.services.appointment import AppointmentService
from app.repositories.appointment import AppointmentRepository

DatabaseSession = Annotated[Session, Depends(get_db)]


def get_specialty_controller(db: DatabaseSession):
    return SpecialtyController(SpecialtyService(SpecialtyRepository(db)))


def get_doctor_controller(db: DatabaseSession):
    return DoctorController(DoctorService(DoctorRepository(db), SpecialtyRepository(db)))


def get_patient_controller(db: DatabaseSession):
    return PatientController(PatientService(PatientRepository(db)))


def get_appointment_controller(db: DatabaseSession):
    return AppointmentController(AppointmentService(
        AppointmentRepository(db), DoctorRepository(db), PatientRepository(db)
    ))
