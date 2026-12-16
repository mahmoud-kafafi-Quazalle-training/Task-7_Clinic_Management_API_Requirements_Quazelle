from app.constants.appointment_status import AppointmentStatus
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.doctor import DoctorController
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from app.schemas.related import RelatedAppointmentResponse


# Get the controller for this request.
def get_doctor_controller(
    request: Request,
) -> DoctorController:
    return request.app.state.doctor_controller


router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.post("", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
# Validate the request and call the controller.
def create_doctor(
    request: DoctorCreate,
    controller: DoctorController = Depends(get_doctor_controller),
) -> Doctor:
    return controller.create(request)


@router.get("", response_model=list[DoctorResponse])
# Validate the request and call the controller.
def get_doctors(
    controller: DoctorController = Depends(get_doctor_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    is_available: bool | None = Query(None),
) -> list[Doctor]:
    return controller.get_all(limit, offset, is_available)


@router.get("/{doctor_id}", response_model=DoctorResponse)
# Validate the request and call the controller.
def get_doctor(
    doctor_id: int = Path(..., gt=0),
    controller: DoctorController = Depends(get_doctor_controller),
) -> Doctor:
    return controller.get_by_id(doctor_id)


@router.put("/{doctor_id}", response_model=DoctorResponse)
# Validate the request and call the controller.
def update_doctor(
    request: DoctorUpdate,
    doctor_id: int = Path(..., gt=0),
    controller: DoctorController = Depends(get_doctor_controller),
) -> Doctor:
    return controller.update(doctor_id, request)


@router.delete("/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
# Validate the request and call the controller.
def delete_doctor(
    doctor_id: int = Path(..., gt=0),
    controller: DoctorController = Depends(get_doctor_controller),
) -> Response:
    controller.delete(doctor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{doctor_id}/appointments", response_model=list[RelatedAppointmentResponse])
# Validate the request and call the controller.
def get_doctor_appointments(
    doctor_id: int = Path(..., gt=0),
    controller: DoctorController = Depends(get_doctor_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: AppointmentStatus | None = Query(None),
) -> list[dict]:
    return controller.get_appointments(doctor_id, limit, offset, status)

