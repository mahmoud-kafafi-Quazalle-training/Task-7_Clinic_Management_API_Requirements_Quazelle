class Patient:
    def __init__(
        self,
        id: int,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> None:
        self.id = id
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.date_of_birth = date_of_birth
        self.gender = gender
