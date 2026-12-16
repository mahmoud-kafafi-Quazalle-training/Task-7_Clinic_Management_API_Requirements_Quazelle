from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.specialty import SpecialtyController
from app.models.specialty import Specialty
from app.schemas.specialty import (
    SpecialtyCreate,
    SpecialtyUpdate,
    SpecialtyResponse,
    SpecialtyDoctorResponse,
)

# Get the controller for this request.
def get_specialty_controller(
    request: Request,
) -> SpecialtyController:
    return request.app.state.specialty_controller


router = APIRouter(prefix="/specialties", tags=["Specialties"])


@router.post("", response_model=SpecialtyResponse, status_code=status.HTTP_201_CREATED)
# Validate the request and call the controller.
def create_specialty(
    request: SpecialtyCreate,
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.create(request)


@router.get("", response_model=list[SpecialtyResponse])
# Validate the request and call the controller.
def get_specialties(
    controller: SpecialtyController = Depends(get_specialty_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Specialty]:
    return controller.get_all(limit, offset)


@router.get("/{specialty_id}", response_model=SpecialtyResponse)
# Validate the request and call the controller.
def get_specialty(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.get_by_id(specialty_id)


@router.put("/{specialty_id}", response_model=SpecialtyResponse)
# Validate the request and call the controller.
def update_specialty(
    request: SpecialtyUpdate,
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Specialty:
    return controller.update(specialty_id, request)


@router.delete("/{specialty_id}", status_code=status.HTTP_204_NO_CONTENT)
# Validate the request and call the controller.
def delete_specialty(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
) -> Response:
    controller.delete(specialty_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{specialty_id}/doctors", response_model=list[SpecialtyDoctorResponse])
# Validate the request and call the controller.
def get_specialty_doctors(
    specialty_id: int = Path(..., gt=0),
    controller: SpecialtyController = Depends(get_specialty_controller),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    is_available: bool | None = Query(None),
) -> list[dict]:
    return controller.get_doctors(specialty_id, limit, offset, is_available)

