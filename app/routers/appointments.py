from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.constants.appointment_status import AppointmentStatus
from app.controllers.appointment import AppointmentController
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentCreate, AppointmentUpdate, AppointmentStatusUpdate, AppointmentResponse,
)


def get_appointment_controller(request: Request) -> AppointmentController:
    return request.app.state.appointment_controller


router = APIRouter(prefix="/appointments", tags=["Appointments"])
Controller = Annotated[AppointmentController, Depends(get_appointment_controller)]
AppointmentId = Annotated[int, Path(gt=0)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]
FilterId = Annotated[int | None, Query(gt=0)]


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(request: AppointmentCreate, controller: Controller) -> Appointment:
    return controller.create(request)


@router.get("", response_model=list[AppointmentResponse])
def get_appointments(
    controller: Controller,
    limit: Limit = 10,
    offset: Offset = 0,
    status: AppointmentStatus | None = None,
    doctor_id: FilterId = None,
    patient_id: FilterId = None,
) -> list[Appointment]:
    return controller.get_all(limit, offset, status, doctor_id, patient_id)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(appointment_id: AppointmentId, controller: Controller) -> Appointment:
    return controller.get_by_id(appointment_id)


@router.put("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(appointment_id: AppointmentId, request: AppointmentUpdate,
                       controller: Controller) -> Appointment:
    return controller.update(appointment_id, request)


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
def update_appointment_status(appointment_id: AppointmentId, request: AppointmentStatusUpdate,
                              controller: Controller) -> Appointment:
    return controller.update_status(appointment_id, request)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: AppointmentId, controller: Controller) -> Response:
    controller.delete(appointment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
