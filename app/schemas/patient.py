from datetime import date
from pydantic import BaseModel, ConfigDict, StrictStr


class PatientCreate(BaseModel):
    full_name: StrictStr
    email: StrictStr
    phone: StrictStr
    date_of_birth: date
    gender: StrictStr


class PatientUpdate(PatientCreate):
    """PUT requires all editable patient fields."""


class PatientResponse(PatientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
