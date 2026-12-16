from app.schemas.query import DoctorQuery, PaginationQuery
from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Response, status
from app.controllers.specialty import SpecialtyController
from app.models.specialty import Specialty
from app.schemas.specialty import SpecialtyCreate, SpecialtyUpdate, SpecialtyResponse, SpecialtyDoctorResponse
from app.dependencies import get_specialty_controller
router = APIRouter(prefix='/specialties', tags=['Specialties'])

# Pass the new record data to the controller.
@router.post('', response_model=SpecialtyResponse, status_code=status.HTTP_201_CREATED)
def create_specialty(
    request: SpecialtyCreate,
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
) -> Specialty:
    return controller.create(request)

# Read the requested record or list.
@router.get('', response_model=list[SpecialtyResponse])
def get_specialties(
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
    query: Annotated[PaginationQuery, Query()],
) -> list[Specialty]:
    return controller.get_all(query.limit, query.offset)

# Read the requested record or list.
@router.get('/{specialty_id}', response_model=SpecialtyResponse)
def get_specialty(
    specialty_id: Annotated[int, Path(gt=0)],
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
) -> Specialty:
    return controller.get_by_id(specialty_id)

# Pass the requested changes to the controller.
@router.put('/{specialty_id}', response_model=SpecialtyResponse)
def update_specialty(
    specialty_id: Annotated[int, Path(gt=0)],
    request: SpecialtyUpdate,
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
) -> Specialty:
    return controller.update(specialty_id, request)

# Delete the record and return an empty response.
@router.delete('/{specialty_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_specialty(
    specialty_id: Annotated[int, Path(gt=0)],
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
) -> Response:
    controller.delete(specialty_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Read the requested record or list.
@router.get('/{specialty_id}/doctors', response_model=list[SpecialtyDoctorResponse])
def get_specialty_doctors(
    specialty_id: Annotated[int, Path(gt=0)],
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
    query: Annotated[DoctorQuery, Query()],
) -> list[dict[str, object]]:
    return controller.get_doctors(specialty_id, query.limit, query.offset, query.is_available)
