import sqlite3
from app.database import get_connection
from app.models.specialty import Specialty


class SpecialtyRepository:
    def _to_model(self, row: sqlite3.Row) -> Specialty:
        return Specialty(row["id"], row["name"], row["description"])

    def create(self, name: str, description: str) -> Specialty:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "INSERT INTO specialties (name, description) VALUES (?, ?)",
                (name, description),
            )
            specialty = Specialty(int(cursor.lastrowid), name, description)
            connection.commit()
            return specialty
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, specialty_id: int) -> Specialty | None:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT id, name, description FROM specialties WHERE id = ?",
                (specialty_id,),
            ).fetchone()
            if row is None:
                return None
            return self._to_model(row)
        finally:
            connection.close()

    def get_all(self, limit: int, offset: int) -> list[Specialty]:
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT id, name, description FROM specialties ORDER BY id LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
            return [self._to_model(row) for row in rows]
        finally:
            connection.close()

    def update(
        self,
        specialty_id: int,
        name: str,
        description: str,
    ) -> Specialty | None:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE specialties SET name = ?, description = ? WHERE id = ?",
                (name, description, specialty_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return None
            return Specialty(specialty_id, name, description)
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _doctors_table_exists(self, connection: sqlite3.Connection) -> bool:
        return connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'doctors'"
        ).fetchone() is not None

    def get_doctors(
        self,
        specialty_id: int,
        limit: int,
        offset: int,
    ) -> list[dict]:
        connection = get_connection()
        try:
            # No doctors exist until the doctors module creates its table.
            if not self._doctors_table_exists(connection):
                return []
            rows = connection.execute(
                "SELECT id, full_name, email, phone, specialty_id, years_of_experience, "
                "is_available FROM doctors WHERE specialty_id = ? ORDER BY id LIMIT ? OFFSET ?",
                (specialty_id, limit, offset),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

    def has_doctors(self, specialty_id: int) -> bool:
        connection = get_connection()
        try:
            if not self._doctors_table_exists(connection):
                return False
            return connection.execute(
                "SELECT 1 FROM doctors WHERE specialty_id = ? LIMIT 1", (specialty_id,)
            ).fetchone() is not None
        finally:
            connection.close()

    def delete(self, specialty_id: int) -> bool:
        connection = get_connection()
        try:
            # Keep the relationship check and deletion in one write transaction.
            connection.execute("BEGIN IMMEDIATE")
            if self._doctors_table_exists(connection):
                linked = connection.execute(
                    "SELECT 1 FROM doctors WHERE specialty_id = ? LIMIT 1", (specialty_id,)
                ).fetchone()
                if linked:
                    raise sqlite3.IntegrityError("Specialty is referenced by doctors")
            cursor = connection.execute("DELETE FROM specialties WHERE id = ?", (specialty_id,))
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()
