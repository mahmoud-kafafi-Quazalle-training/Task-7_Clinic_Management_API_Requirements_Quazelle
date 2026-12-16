from app.constants.appointment_status import AppointmentStatus
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.patient import PatientController
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.schemas.related import RelatedAppointmentResponse


# Get the controller for this request.
def get_patient_controller(
    request: Request,
) -> PatientController:
    return request.app.state.patient_controller


router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
# Validate the request and call the controller.
def create_patient(
    request: PatientCreate,
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.create(request)


@router.get("", response_model=list[PatientResponse])
# Validate the request and call the controller.
def get_patients(
    controller: PatientController = Depends(get_patient_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Patient]:
    return controller.get_all(limit, offset)


@router.get("/{patient_id}", response_model=PatientResponse)
# Validate the request and call the controller.
def get_patient(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.get_by_id(patient_id)


@router.put("/{patient_id}", response_model=PatientResponse)
# Validate the request and call the controller.
def update_patient(
    request: PatientUpdate,
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.update(patient_id, request)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
# Validate the request and call the controller.
def delete_patient(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Response:
    controller.delete(patient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{patient_id}/appointments", response_model=list[RelatedAppointmentResponse])
# Validate the request and call the controller.
def get_patient_appointments(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: AppointmentStatus | None = Query(None),
) -> list[dict]:
    return controller.get_appointments(patient_id, limit, offset, status)

