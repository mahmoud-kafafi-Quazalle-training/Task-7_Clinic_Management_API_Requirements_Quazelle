"""Build the objects that each API request needs."""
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


# Build the specialty layers using the request Session.
def get_specialty_controller(
    db: Annotated[Session, Depends(get_db)],
) -> SpecialtyController:
    repository = SpecialtyRepository(db)
    service = SpecialtyService(repository)
    controller = SpecialtyController(service)
    return controller


# Build the doctor layers using the request Session.
def get_doctor_controller(
    db: Annotated[Session, Depends(get_db)],
) -> DoctorController:
    repository = DoctorRepository(db)
    specialty_repository = SpecialtyRepository(db)
    service = DoctorService(repository, specialty_repository)
    controller = DoctorController(service)
    return controller


# Build the patient layers using the request Session.
def get_patient_controller(
    db: Annotated[Session, Depends(get_db)],
) -> PatientController:
    repository = PatientRepository(db)
    service = PatientService(repository)
    controller = PatientController(service)
    return controller


# Build the appointment layers using the request Session.
def get_appointment_controller(
    db: Annotated[Session, Depends(get_db)],
) -> AppointmentController:
    repository = AppointmentRepository(db)
    doctor_repository = DoctorRepository(db)
    patient_repository = PatientRepository(db)
    service = AppointmentService(repository, doctor_repository, patient_repository)
    controller = AppointmentController(service)
    return controller

