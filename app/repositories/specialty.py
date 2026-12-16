from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.specialty import Specialty
from app.models.doctor import Doctor


class SpecialtyRepository:
    # Keep the database Session used by this request.
    def __init__(self, db: Session) -> None:
        self.db = db

    # Save the transaction, or undo it if saving fails.
    def _commit(self) -> None:
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # Create and save one specialty.
    def create(
        self,
        name: str,
        description: str,
    ) -> Specialty:
        specialty = Specialty(
            name=name,
            description=description,
        )

        self.db.add(specialty)
        self._commit()
        self.db.refresh(specialty)
        return specialty

    # Find one specialty by its ID.
    def get_by_id(self, specialty_id: int) -> Specialty | None:
        return self.db.get(Specialty, specialty_id)

    # Read a page of specialty records after applying filters.
    def get_all(
        self,
        limit: int,
        offset: int,
    ) -> list[Specialty]:
        statement = select(Specialty)

        statement = statement.order_by(Specialty.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        results = self.db.scalars(statement)
        return list(results)

    # Find the specialty, change its fields, and save it.
    def update(
        self,
        specialty_id: int,
        name: str,
        description: str,
    ) -> Specialty | None:
        specialty = self.get_by_id(specialty_id)

        if specialty is None:
            return None

        specialty.name = name
        specialty.description = description

        self._commit()
        self.db.refresh(specialty)
        return specialty

    # Delete the record if it exists. Database rules protect related records.
    def delete(self, specialty_id: int) -> bool:
        specialty = self.get_by_id(specialty_id)

        if specialty is None:
            return False

        self.db.delete(specialty)
        self._commit()
        return True

    # Read records linked to this specialty, with optional filtering.
    def get_doctors(
        self,
        specialty_id: int,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[dict[str, object]]:
        statement = select(Doctor)
        statement = statement.where(Doctor.specialty_id == specialty_id)

        if is_available is not None:
            statement = statement.where(Doctor.is_available == is_available)

        statement = statement.order_by(Doctor.id)
        statement = statement.limit(limit)
        statement = statement.offset(offset)

        records = self.db.scalars(statement)
        results = []

        for doctor in records:
            results.append({
                "id": doctor.id,
                "full_name": doctor.full_name,
                "email": doctor.email,
                "phone": doctor.phone,
                "specialty_id": doctor.specialty_id,
                "years_of_experience": doctor.years_of_experience,
                "is_available": doctor.is_available,
            })

        return results

    # Check whether this specialty still has doctors.
    def has_doctors(self, specialty_id: int) -> bool:
        statement = select(Doctor.id)
        statement = statement.where(Doctor.specialty_id == specialty_id)
        statement = statement.limit(1)

        doctor_id = self.db.scalar(statement)
        return doctor_id is not None
