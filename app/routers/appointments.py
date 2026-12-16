from app.schemas.query import AppointmentQuery
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.appointment import AppointmentController
from app.models.appointment import Appointment
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentStatusUpdate, AppointmentResponse
from app.dependencies import get_appointment_controller
router = APIRouter(prefix='/appointments', tags=['Appointments'])

@router.post('', response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    request: AppointmentCreate,
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
) -> Appointment:
    return controller.create(request)

@router.get('', response_model=list[AppointmentResponse])
def get_appointments(
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
    query: Annotated[AppointmentQuery, Query()],
) -> list[Appointment]:
    return controller.get_all(query.limit, query.offset, query.status, query.doctor_id, query.patient_id)

@router.get('/{appointment_id}', response_model=AppointmentResponse)
def get_appointment(
    appointment_id: Annotated[int, Path(gt=0)],
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
) -> Appointment:
    return controller.get_by_id(appointment_id)

@router.put('/{appointment_id}', response_model=AppointmentResponse)
def update_appointment(
    appointment_id: Annotated[int, Path(gt=0)],
    request: AppointmentUpdate,
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
) -> Appointment:
    return controller.update(appointment_id, request)

@router.patch('/{appointment_id}/status', response_model=AppointmentResponse)
def update_appointment_status(
    appointment_id: Annotated[int, Path(gt=0)],
    request: AppointmentStatusUpdate,
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
) -> Appointment:
    return controller.update_status(appointment_id, request)

@router.delete('/{appointment_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(
    appointment_id: Annotated[int, Path(gt=0)],
    controller: Annotated[AppointmentController, Depends(get_appointment_controller)],
) -> Response:
    controller.delete(appointment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
