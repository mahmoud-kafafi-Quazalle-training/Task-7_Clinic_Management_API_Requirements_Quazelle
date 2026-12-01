from app.database import database_transaction
from app.models.specialty import Specialty


class SpecialtyRepository:
    def create(self, name: str, description: str) -> Specialty:
        with database_transaction() as connection:
            cursor = connection.execute(
                "INSERT INTO specialties (name, description) VALUES (?, ?)",
                (name, description),
            )
            return Specialty(int(cursor.lastrowid), name, description)
