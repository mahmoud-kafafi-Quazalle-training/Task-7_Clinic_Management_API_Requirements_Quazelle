from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.controllers.specialty import SpecialtyController
from app.dependencies import get_specialty_controller
from app.models.specialty import Specialty
from app.schemas.specialty import SpecialtyCreate, SpecialtyResponse
from app.services.specialty import BlankSpecialtyNameError

router = APIRouter(prefix="/specialties", tags=["Specialties"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SpecialtyResponse)
def create_specialty(
    request: SpecialtyCreate,
    controller: Annotated[SpecialtyController, Depends(get_specialty_controller)],
) -> Specialty:
    try:
        return controller.create(request)
    except BlankSpecialtyNameError as error:
        raise HTTPException(
            status_code=422,
            detail=[{"loc": ["body", "name"], "msg": str(error), "type": "value_error"}],
        ) from error
