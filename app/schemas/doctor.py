from pydantic import BaseModel, ConfigDict, Field, StrictStr, StrictBool


class DoctorCreate(BaseModel):
    full_name: StrictStr
    email: StrictStr
    phone: StrictStr
    specialty_id: int = Field(gt=0, strict=True)
    years_of_experience: int = Field(ge=0, strict=True)
    is_available: StrictBool


class DoctorUpdate(DoctorCreate):
    """PUT requires all editable doctor fields."""


class DoctorResponse(DoctorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
