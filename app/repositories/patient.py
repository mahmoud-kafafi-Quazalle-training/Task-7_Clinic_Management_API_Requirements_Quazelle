import sqlite3
from app.database import get_connection
from app.models.patient import Patient


class PatientRepository:
    def _to_model(self, row: sqlite3.Row) -> Patient:
        return Patient(
            row["id"],
            row["full_name"],
            row["email"],
            row["phone"],
            row["date_of_birth"],
            row["gender"],
        )

    def create(
        self,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "INSERT INTO patients (full_name, email, phone, date_of_birth, gender) VALUES (?, ?, ?, ?, ?)",
                (full_name, email, phone, date_of_birth, gender),
            )
            connection.commit()
            return Patient(int(cursor.lastrowid), full_name, email, phone, date_of_birth, gender)
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, patient_id: int) -> Patient | None:
        connection = get_connection()
        try:
            row = connection.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
            if row is None:
                return None
            return self._to_model(row)
        finally:
            connection.close()

    def get_all(self, limit: int, offset: int) -> list[Patient]:
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT * FROM patients ORDER BY id LIMIT ? OFFSET ?", (limit, offset)
            ).fetchall()
            return [self._to_model(row) for row in rows]
        finally:
            connection.close()

    def update(
        self,
        patient_id: int,
        full_name: str,
        email: str,
        phone: str,
        date_of_birth: str,
        gender: str,
    ) -> Patient | None:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE patients SET full_name = ?, email = ?, phone = ?, date_of_birth = ?, gender = ? WHERE id = ?",
                (full_name, email, phone, date_of_birth, gender, patient_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return None
            return Patient(patient_id, full_name, email, phone, date_of_birth, gender)
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete(self, patient_id: int) -> bool:
        connection = get_connection()
        try:
            # Keep the relationship check and deletion in one write transaction.
            connection.execute("BEGIN IMMEDIATE")
            appointments_table = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'appointments'"
            ).fetchone()
            if appointments_table is not None:
                appointment = connection.execute(
                    "SELECT 1 FROM appointments WHERE patient_id = ? LIMIT 1", (patient_id,)
                ).fetchone()
                if appointment is not None:
                    raise sqlite3.IntegrityError("Patient has appointments")
            cursor = connection.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_appointments(
        self,
        patient_id: int,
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
            query = "SELECT * FROM appointments WHERE patient_id = ?"
            values = [patient_id]
            if status is not None:
                query += " AND status = ?"
                values.append(status)
            query += " ORDER BY id LIMIT ? OFFSET ?"
            values.extend([limit, offset])
            rows = connection.execute(query, values).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

