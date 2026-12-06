from app.constants.appointment_status import AppointmentStatus
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.patient import PatientController
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.schemas.related import RelatedAppointmentResponse


def get_patient_controller(request: Request) -> PatientController:
    return request.app.state.patient_controller


router = APIRouter(prefix="/patients", tags=["Patients"])
Controller = Annotated[PatientController, Depends(get_patient_controller)]
PatientId = Annotated[int, Path(gt=0)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(request: PatientCreate, controller: Controller) -> Patient:
    return controller.create(request)


@router.get("", response_model=list[PatientResponse])
def get_patients(controller: Controller, limit: Limit = 10, offset: Offset = 0) -> list[Patient]:
    return controller.get_all(limit, offset)


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: PatientId, controller: Controller) -> Patient:
    return controller.get_by_id(patient_id)


@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: PatientId, request: PatientUpdate, controller: Controller) -> Patient:
    return controller.update(patient_id, request)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(patient_id: PatientId, controller: Controller) -> Response:
    controller.delete(patient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{patient_id}/appointments", response_model=list[RelatedAppointmentResponse])
def get_patient_appointments(
    patient_id: PatientId,
    controller: Controller,
    limit: Limit = 10,
    offset: Offset = 0,
    status: AppointmentStatus | None = None,
) -> list[dict]:
    return controller.get_appointments(patient_id, limit, offset, status)

