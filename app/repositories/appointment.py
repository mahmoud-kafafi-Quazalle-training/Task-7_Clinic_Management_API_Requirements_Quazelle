import sqlite3
from app.database import get_connection
from app.models.appointment import Appointment


class AppointmentRepository:
    def _to_model(self, row: sqlite3.Row) -> Appointment:
        return Appointment(
            row["id"],
            row["doctor_id"],
            row["patient_id"],
            row["appointment_date"],
            row["appointment_time"],
            row["reason"],
            row["status"],
        )

    def create(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> Appointment:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "INSERT INTO appointments (doctor_id, patient_id, appointment_date, "
                "appointment_time, reason, status) VALUES (?, ?, ?, ?, ?, ?)",
                (doctor_id, patient_id, appointment_date, appointment_time, reason, status),
            )
            connection.commit()
            return Appointment(
                int(cursor.lastrowid),
                doctor_id,
                patient_id,
                appointment_date,
                appointment_time,
                reason,
                status,
            )
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, appointment_id: int) -> Appointment | None:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
            ).fetchone()
            if row is None:
                return None
            return self._to_model(row)
        finally:
            connection.close()

    def get_all(
        self,
        limit: int,
        offset: int,
        status: str | None = None,
        doctor_id: int | None = None,
        patient_id: int | None = None,
    ) -> list[Appointment]:
        # Only fixed SQL fragments are assembled; values always use placeholders.
        clauses = []
        values = []
        if status is not None:
            clauses.append("status = ?")
            values.append(status)
        if doctor_id is not None:
            clauses.append("doctor_id = ?")
            values.append(doctor_id)
        if patient_id is not None:
            clauses.append("patient_id = ?")
            values.append(patient_id)
        query = "SELECT * FROM appointments"
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id LIMIT ? OFFSET ?"
        values.extend([limit, offset])
        connection = get_connection()
        try:
            rows = connection.execute(query, values).fetchall()
            return [self._to_model(row) for row in rows]
        finally:
            connection.close()

    def has_conflict(
        self,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        excluded_id: int = 0,
    ) -> bool:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT 1 FROM appointments WHERE appointment_date = ? AND appointment_time = ? "
                "AND (doctor_id = ? OR patient_id = ?) AND id != ? LIMIT 1",
                (appointment_date, appointment_time, doctor_id, patient_id, excluded_id),
            ).fetchone()
            return row is not None
        finally:
            connection.close()

    def update(
        self,
        appointment_id: int,
        doctor_id: int,
        patient_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str,
    ) -> Appointment | None:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE appointments SET doctor_id = ?, patient_id = ?, appointment_date = ?, "
                "appointment_time = ?, reason = ?, status = ? WHERE id = ?",
                (doctor_id, patient_id, appointment_date, appointment_time, reason, status, appointment_id),
            )
            connection.commit()
            if not cursor.rowcount:
                return None
            return Appointment(
                appointment_id,
                doctor_id,
                patient_id,
                appointment_date,
                appointment_time,
                reason,
                status,
            )
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_status(self, appointment_id: int, status: str) -> Appointment | None:
        connection = get_connection()
        try:
            connection.execute("UPDATE appointments SET status = ? WHERE id = ?", (status, appointment_id))
            row = connection.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,)).fetchone()
            connection.commit()
            if row is None:
                return None
            return self._to_model(row)
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete(self, appointment_id: int) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()
