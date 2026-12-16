from app.schemas.query import PaginationQuery, RelatedAppointmentQuery
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.patient import PatientController
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.schemas.related import RelatedAppointmentResponse
from app.dependencies import get_patient_controller
router = APIRouter(prefix='/patients', tags=['Patients'])

@router.post('', response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    request: PatientCreate,
    controller: Annotated[PatientController, Depends(get_patient_controller)],
) -> Patient:
    return controller.create(request)

@router.get('', response_model=list[PatientResponse])
def get_patients(
    controller: Annotated[PatientController, Depends(get_patient_controller)],
    query: Annotated[PaginationQuery, Query()],
) -> list[Patient]:
    return controller.get_all(query.limit, query.offset)

@router.get('/{patient_id}', response_model=PatientResponse)
def get_patient(
    patient_id: Annotated[int, Path(gt=0)],
    controller: Annotated[PatientController, Depends(get_patient_controller)],
) -> Patient:
    return controller.get_by_id(patient_id)

@router.put('/{patient_id}', response_model=PatientResponse)
def update_patient(
    patient_id: Annotated[int, Path(gt=0)],
    request: PatientUpdate,
    controller: Annotated[PatientController, Depends(get_patient_controller)],
) -> Patient:
    return controller.update(patient_id, request)

@router.delete('/{patient_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: Annotated[int, Path(gt=0)],
    controller: Annotated[PatientController, Depends(get_patient_controller)],
) -> Response:
    controller.delete(patient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get('/{patient_id}/appointments', response_model=list[RelatedAppointmentResponse])
def get_patient_appointments(
    patient_id: Annotated[int, Path(gt=0)],
    controller: Annotated[PatientController, Depends(get_patient_controller)],
    query: Annotated[RelatedAppointmentQuery, Query()],
) -> list[dict[str, object]]:
    return controller.get_appointments(patient_id, query.limit, query.offset, query.status)
