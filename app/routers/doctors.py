from app.schemas.query import DoctorQuery, RelatedAppointmentQuery
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.doctor import DoctorController
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from app.schemas.related import RelatedAppointmentResponse
from app.dependencies import get_doctor_controller
router = APIRouter(prefix='/doctors', tags=['Doctors'])

@router.post('', response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor(
    request: DoctorCreate,
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
) -> Doctor:
    return controller.create(request)

@router.get('', response_model=list[DoctorResponse])
def get_doctors(
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
    query: Annotated[DoctorQuery, Query()],
) -> list[Doctor]:
    return controller.get_all(query.limit, query.offset, query.is_available)

@router.get('/{doctor_id}', response_model=DoctorResponse)
def get_doctor(
    doctor_id: Annotated[int, Path(gt=0)],
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
) -> Doctor:
    return controller.get_by_id(doctor_id)

@router.put('/{doctor_id}', response_model=DoctorResponse)
def update_doctor(
    doctor_id: Annotated[int, Path(gt=0)],
    request: DoctorUpdate,
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
) -> Doctor:
    return controller.update(doctor_id, request)

@router.delete('/{doctor_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_doctor(
    doctor_id: Annotated[int, Path(gt=0)],
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
) -> Response:
    controller.delete(doctor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get('/{doctor_id}/appointments', response_model=list[RelatedAppointmentResponse])
def get_doctor_appointments(
    doctor_id: Annotated[int, Path(gt=0)],
    controller: Annotated[DoctorController, Depends(get_doctor_controller)],
    query: Annotated[RelatedAppointmentQuery, Query()],
) -> list[dict[str, object]]:
    return controller.get_appointments(doctor_id, query.limit, query.offset, query.status)
