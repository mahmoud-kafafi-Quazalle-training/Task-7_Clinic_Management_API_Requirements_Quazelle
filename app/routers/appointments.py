from app.constants.appointment_status import AppointmentStatus
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.appointment import AppointmentController
from app.models.appointment import Appointment
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentStatusUpdate, AppointmentResponse
from app.dependencies import get_appointment_controller

router = APIRouter(prefix='/appointments', tags=['Appointments'])

# Pass the new record data to the controller.
@router.post('', response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    request: AppointmentCreate,
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.create(request)

# Read a page of appointments with optional filters.
@router.get('', response_model=list[AppointmentResponse])
def get_appointments(
    controller: AppointmentController = Depends(get_appointment_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: AppointmentStatus | None = Query(None),
    doctor_id: int | None = Query(None, gt=0),
    patient_id: int | None = Query(None, gt=0),
) -> list[Appointment]:
    return controller.get_all(limit, offset, status, doctor_id, patient_id)

# Read the requested record or list.
@router.get('/{appointment_id}', response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.get_by_id(appointment_id)

# Pass the requested changes to the controller.
@router.put('/{appointment_id}', response_model=AppointmentResponse)
def update_appointment(
    request: AppointmentUpdate,
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.update(appointment_id, request)

# Pass the requested changes to the controller.
@router.patch('/{appointment_id}/status', response_model=AppointmentResponse)
def update_appointment_status(
    request: AppointmentStatusUpdate,
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.update_status(appointment_id, request)

# Delete the record and return an empty response.
@router.delete('/{appointment_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Response:
    controller.delete(appointment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
