from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError
from app.routers.appointments import router as appointments_router
from app.routers.patients import router as patients_router
from app.routers.doctors import router as doctors_router
from app.routers.specialties import router as specialties_router
from app.exceptions import NotFoundError, InvalidInputError, ConflictError
from app.handlers.not_found import handle_not_found
from app.handlers.invalid_input import handle_invalid_input
from app.handlers.conflict import handle_conflict
from app.handlers.database_error import handle_database_error


# Create the API and register its routes and error handlers.
def create_app() -> FastAPI:
    # Apply migrations before starting the server: alembic upgrade head.
    application = FastAPI(title="Clinic Management API")
    for router in (specialties_router, doctors_router, patients_router, appointments_router):
        application.include_router(router)
    application.add_exception_handler(NotFoundError, handle_not_found)
    application.add_exception_handler(InvalidInputError, handle_invalid_input)
    application.add_exception_handler(ConflictError, handle_conflict)
    application.add_exception_handler(SQLAlchemyError, handle_database_error)
    return application


app = create_app()
