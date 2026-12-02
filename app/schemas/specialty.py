from pydantic import BaseModel, ConfigDict, StrictStr


class SpecialtyCreate(BaseModel):
    name: StrictStr
    description: StrictStr


class SpecialtyUpdate(BaseModel):
    name: StrictStr
    description: StrictStr


class SpecialtyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str

class SpecialtyDoctorResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    specialty_id: int
    years_of_experience: int
    is_available: bool
