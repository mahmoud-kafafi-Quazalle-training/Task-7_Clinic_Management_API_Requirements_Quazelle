from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.constants.appointment_status import AppointmentStatus
from app.controllers.appointment import AppointmentController
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentCreate, AppointmentUpdate, AppointmentStatusUpdate, AppointmentResponse,
)


# Get the controller for this request.
def get_appointment_controller(
    request: Request,
) -> AppointmentController:
    return request.app.state.appointment_controller


router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
# Validate the request and call the controller.
def create_appointment(
    request: AppointmentCreate,
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.create(request)


@router.get("", response_model=list[AppointmentResponse])
# Validate the request and call the controller.
def get_appointments(
    controller: AppointmentController = Depends(get_appointment_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: AppointmentStatus | None = Query(None),
    doctor_id: int | None = Query(None, gt=0),
    patient_id: int | None = Query(None, gt=0),
) -> list[Appointment]:
    return controller.get_all(limit, offset, status, doctor_id, patient_id)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
# Validate the request and call the controller.
def get_appointment(
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.get_by_id(appointment_id)


@router.put("/{appointment_id}", response_model=AppointmentResponse)
# Validate the request and call the controller.
def update_appointment(
    request: AppointmentUpdate,
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.update(appointment_id, request)


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
# Validate the request and call the controller.
def update_appointment_status(
    request: AppointmentStatusUpdate,
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Appointment:
    return controller.update_status(appointment_id, request)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
# Validate the request and call the controller.
def delete_appointment(
    appointment_id: int = Path(..., gt=0),
    controller: AppointmentController = Depends(get_appointment_controller),
) -> Response:
    controller.delete(appointment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
