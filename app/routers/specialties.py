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
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.create(request)

# Read the requested record or list.
@router.get('', response_model=list[SpecialtyResponse])
def get_specialties(
    controller: SpecialtyController = Depends(get_specialty_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Specialty]:
    return controller.get_all(limit, offset)

# Read the requested record or list.
@router.get('/{specialty_id}', response_model=SpecialtyResponse)
def get_specialty(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.get_by_id(specialty_id)

# Pass the requested changes to the controller.
@router.put('/{specialty_id}', response_model=SpecialtyResponse)
def update_specialty(
    request: SpecialtyUpdate,
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.update(specialty_id, request)

# Delete the record and return an empty response.
@router.delete('/{specialty_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_specialty(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Response:
    controller.delete(specialty_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Read the requested record or list.
@router.get('/{specialty_id}/doctors', response_model=list[SpecialtyDoctorResponse])
def get_specialty_doctors(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    is_available: bool | None = Query(None),
) -> list[dict[str, object]]:
    return controller.get_doctors(specialty_id, limit, offset, is_available)
