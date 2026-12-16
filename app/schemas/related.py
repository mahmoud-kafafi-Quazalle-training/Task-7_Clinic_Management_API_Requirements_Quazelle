from datetime import date, time
from pydantic import BaseModel


class RelatedAppointmentResponse(BaseModel):
    id: int
    doctor_id: int
    patient_id: int
    appointment_date: date
    appointment_time: time
    reason: str
    status: str
