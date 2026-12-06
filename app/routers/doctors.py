from app.constants.appointment_status import AppointmentStatus
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.doctor import DoctorController
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from app.schemas.related import RelatedAppointmentResponse


def get_doctor_controller(request: Request) -> DoctorController:
    return request.app.state.doctor_controller


router = APIRouter(prefix="/doctors", tags=["Doctors"])
Controller = Annotated[DoctorController, Depends(get_doctor_controller)]
DoctorId = Annotated[int, Path(gt=0)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


@router.post("", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor(request: DoctorCreate, controller: Controller) -> Doctor:
    return controller.create(request)


@router.get("", response_model=list[DoctorResponse])
def get_doctors(
    controller: Controller,
    limit: Limit = 10,
    offset: Offset = 0,
    is_available: bool | None = None,
) -> list[Doctor]:
    return controller.get_all(limit, offset, is_available)


@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(doctor_id: DoctorId, controller: Controller) -> Doctor:
    return controller.get_by_id(doctor_id)


@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(doctor_id: DoctorId, request: DoctorUpdate, controller: Controller) -> Doctor:
    return controller.update(doctor_id, request)


@router.delete("/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_doctor(doctor_id: DoctorId, controller: Controller) -> Response:
    controller.delete(doctor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{doctor_id}/appointments", response_model=list[RelatedAppointmentResponse])
def get_doctor_appointments(
    doctor_id: DoctorId,
    controller: Controller,
    limit: Limit = 10,
    offset: Offset = 0,
    status: AppointmentStatus | None = None,
) -> list[dict]:
    return controller.get_appointments(doctor_id, limit, offset, status)

