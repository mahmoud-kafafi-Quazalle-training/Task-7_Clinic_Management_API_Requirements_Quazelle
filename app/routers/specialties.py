from typing import Annotated
from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from app.controllers.specialty import SpecialtyController
from app.models.specialty import Specialty
from app.schemas.specialty import (
    SpecialtyCreate,
    SpecialtyUpdate,
    SpecialtyResponse,
    SpecialtyDoctorResponse,
)

def get_specialty_controller(request: Request) -> SpecialtyController:
    return request.app.state.specialty_controller


router = APIRouter(prefix="/specialties", tags=["Specialties"])
Controller = Annotated[SpecialtyController, Depends(get_specialty_controller)]
SpecialtyId = Annotated[int, Path(gt=0)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


@router.post("", response_model=SpecialtyResponse, status_code=status.HTTP_201_CREATED)
def create_specialty(request: SpecialtyCreate, controller: Controller) -> Specialty:
    return controller.create(request)


@router.get("", response_model=list[SpecialtyResponse])
def get_specialties(controller: Controller, limit: Limit = 10, offset: Offset = 0) -> list[Specialty]:
    return controller.get_all(limit, offset)


@router.get("/{specialty_id}", response_model=SpecialtyResponse)
def get_specialty(specialty_id: SpecialtyId, controller: Controller) -> Specialty:
    return controller.get_by_id(specialty_id)


@router.put("/{specialty_id}", response_model=SpecialtyResponse)
def update_specialty(specialty_id: SpecialtyId, request: SpecialtyUpdate, controller: Controller) -> Specialty:
    return controller.update(specialty_id, request)


@router.delete("/{specialty_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_specialty(specialty_id: SpecialtyId, controller: Controller) -> Response:
    controller.delete(specialty_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{specialty_id}/doctors", response_model=list[SpecialtyDoctorResponse])
def get_specialty_doctors(
    specialty_id: SpecialtyId,
    controller: Controller,
    limit: Limit = 10,
    offset: Offset = 0,
    is_available: bool | None = None,
) -> list[dict]:
    return controller.get_doctors(specialty_id, limit, offset, is_available)

