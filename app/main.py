import sqlite3
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import initialize_database
from app.controllers.appointment import AppointmentController
from app.repositories.appointment import AppointmentRepository
from app.services.appointment import AppointmentService
from app.routers.appointments import router as appointments_router
from app.controllers.patient import PatientController
from app.repositories.patient import PatientRepository
from app.services.patient import PatientService
from app.routers.patients import router as patients_router
from app.controllers.doctor import DoctorController
from app.repositories.doctor import DoctorRepository
from app.services.doctor import DoctorService
from app.routers.doctors import router as doctors_router
from app.controllers.specialty import SpecialtyController
from app.repositories.specialty import SpecialtyRepository
from app.services.specialty import SpecialtyService
from app.routers.specialties import router as specialties_router
from app.exceptions import NotFoundError, InvalidInputError, ConflictError
from app.handlers.not_found import handle_not_found
from app.handlers.invalid_input import handle_invalid_input
from app.handlers.conflict import handle_conflict
from app.handlers.database_error import handle_database_error


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


def create_app() -> FastAPI:
    application = FastAPI(title="Clinic Management API", lifespan=lifespan)
    # Constructor injection: each layer receives the object it uses.
    specialty_repository = SpecialtyRepository()
    specialty_service = SpecialtyService(specialty_repository)
    application.state.specialty_controller = SpecialtyController(specialty_service)
    doctor_service = DoctorService(DoctorRepository(), specialty_repository)
    application.state.doctor_controller = DoctorController(doctor_service)
    application.include_router(doctors_router)
    patient_service = PatientService(PatientRepository())
    application.state.patient_controller = PatientController(patient_service)
    application.include_router(patients_router)
    appointment_service = AppointmentService(
        AppointmentRepository(), DoctorRepository(), PatientRepository()
    )
    application.state.appointment_controller = AppointmentController(appointment_service)
    application.include_router(appointments_router)
    application.add_exception_handler(NotFoundError, handle_not_found)
    application.add_exception_handler(InvalidInputError, handle_invalid_input)
    application.add_exception_handler(ConflictError, handle_conflict)
    application.add_exception_handler(sqlite3.Error, handle_database_error)
    application.include_router(specialties_router)
    return application


app = create_app()
