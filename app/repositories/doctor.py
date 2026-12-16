import sqlite3
from app.database import get_connection
from app.models.doctor import Doctor


class DoctorRepository:
    def _to_model(self, row: sqlite3.Row) -> Doctor:
        return Doctor(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            specialty_id=row["specialty_id"],
            years_of_experience=row["years_of_experience"],
            is_available=bool(row["is_available"]),
        )

    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "INSERT INTO doctors "
                "(full_name, email, phone, specialty_id, years_of_experience, is_available) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (full_name, email, phone, specialty_id, years_of_experience, is_available),
            )
            connection.commit()
            return Doctor(
                int(cursor.lastrowid),
                full_name,
                email,
                phone,
                specialty_id,
                years_of_experience,
                is_available,
            )
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, doctor_id: int) -> Doctor | None:
        connection = get_connection()
        try:
            row = connection.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()
            if row is None:
                return None
            return self._to_model(row)
        finally:
            connection.close()

    def get_all(
        self,
        limit: int,
        offset: int,
        is_available: bool | None = None,
    ) -> list[Doctor]:
        query = "SELECT * FROM doctors"
        values = []
        # False is a filter value too; only None means no filter.
        if is_available is not None:
            query += " WHERE is_available = ?"
            values.append(is_available)
        query += " ORDER BY id LIMIT ? OFFSET ?"
        values.extend([limit, offset])

        connection = get_connection()
        try:
            rows = connection.execute(query, values).fetchall()
            return [self._to_model(row) for row in rows]
        finally:
            connection.close()

    def update(
        self,
        doctor_id: int,
        full_name: str,
        email: str,
        phone: str,
        specialty_id: int,
        years_of_experience: int,
        is_available: bool,
    ) -> Doctor | None:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE doctors SET full_name = ?, email = ?, phone = ?, specialty_id = ?, "
                "years_of_experience = ?, is_available = ? WHERE id = ?",
                (
                    full_name,
                    email,
                    phone,
                    specialty_id,
                    years_of_experience,
                    is_available,
                    doctor_id,
                ),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return None
            return Doctor(
                doctor_id,
                full_name,
                email,
                phone,
                specialty_id,
                years_of_experience,
                is_available,
            )
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete(self, doctor_id: int) -> bool:
        connection = get_connection()
        try:
            # Check and delete in one transaction, including future appointments.
            connection.execute("BEGIN IMMEDIATE")
            appointments_table = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'appointments'"
            ).fetchone()
            if appointments_table is not None:
                appointment = connection.execute(
                    "SELECT 1 FROM appointments WHERE doctor_id = ? LIMIT 1", (doctor_id,)
                ).fetchone()
                if appointment is not None:
                    raise sqlite3.IntegrityError("Doctor has appointments")
            cursor = connection.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_appointments(
        self,
        doctor_id: int,
        limit: int,
        offset: int,
        status: str | None = None,
    ) -> list[dict]:
        connection = get_connection()
        try:
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'appointments'"
            ).fetchone()
            if not exists:
                return []
            query = "SELECT * FROM appointments WHERE doctor_id = ?"
            values = [doctor_id]
            if status is not None:
                query += " AND status = ?"
                values.append(status)
            query += " ORDER BY id LIMIT ? OFFSET ?"
            values.extend([limit, offset])
            rows = connection.execute(query, values).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

