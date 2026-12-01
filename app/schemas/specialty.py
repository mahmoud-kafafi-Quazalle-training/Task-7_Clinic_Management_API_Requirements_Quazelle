from pydantic import BaseModel, ConfigDict, StrictStr


class SpecialtyCreate(BaseModel):
    name: StrictStr
    description: StrictStr


class SpecialtyResponse(BaseModel):
    # Read the response fields from the attributes of a Specialty object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
