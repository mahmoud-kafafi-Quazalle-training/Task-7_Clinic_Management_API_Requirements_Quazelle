from app.constants.appointment_status import AppointmentStatus
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.patient import PatientController
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.schemas.related import RelatedAppointmentResponse
from app.dependencies import get_patient_controller

router = APIRouter(prefix='/patients', tags=['Patients'])

# Pass the new record data to the controller.
@router.post('', response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    request: PatientCreate,
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.create(request)

# Read the requested record or list.
@router.get('', response_model=list[PatientResponse])
def get_patients(
    controller: PatientController = Depends(get_patient_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Patient]:
    return controller.get_all(limit, offset)

# Read the requested record or list.
@router.get('/{patient_id}', response_model=PatientResponse)
def get_patient(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.get_by_id(patient_id)

# Pass the requested changes to the controller.
@router.put('/{patient_id}', response_model=PatientResponse)
def update_patient(
    request: PatientUpdate,
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Patient:
    return controller.update(patient_id, request)

# Delete the record and return an empty response.
@router.delete('/{patient_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
) -> Response:
    controller.delete(patient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Read the requested record or list.
@router.get('/{patient_id}/appointments', response_model=list[RelatedAppointmentResponse])
def get_patient_appointments(
    patient_id: int = Path(..., gt=0),
    controller: PatientController = Depends(get_patient_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: AppointmentStatus | None = Query(None),
) -> list[dict[str, object]]:
    return controller.get_appointments(patient_id, limit, offset, status)
