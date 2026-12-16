class Doctor:
    def __init__(
        self,
        id: int,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> None:
        self.id = id
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.specialty_id = specialty_id
        self.years_of_experience = years_of_experience
        self.is_available = is_available
