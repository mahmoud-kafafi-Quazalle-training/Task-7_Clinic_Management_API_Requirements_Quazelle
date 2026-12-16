class Appointment:
    def __init__(
        self,
        id: int,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> None:
        self.id = id
        self.doctor_id = doctor_id
        self.patient_id = patient_id
        self.appointment_date = appointment_date
        self.appointment_time = appointment_time
        self.reason = reason
        self.status = status
