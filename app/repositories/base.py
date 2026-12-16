from typing import Any, Generic, TypeVar
from sqlalchemy import Select, select
from app.database import Base
from sqlalchemy.orm import Session


ModelT = TypeVar("ModelT", bound=Base)


class Repository(Generic[ModelT]):
    """Shared persistence operations; services keep the business rules."""
    model: type[ModelT]

    # الخطوة 5: نستقبل جلسة الطلب بدلاً من فتح اتصال sqlite3 في كل عملية.
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, entity_id: int) -> ModelT | None:
        return self.db.get(self.model, entity_id)

    def _list(self, statement: Select[tuple[ModelT]], limit: int, offset: int) -> list[ModelT]:
        return list(self.db.scalars(statement.order_by(self.model.id).limit(limit).offset(offset)))

    def get_all(self, limit: int, offset: int) -> list[ModelT]:
        return self._list(select(self.model), limit, offset)

    # add تتتبع الأوبجكت، commit تثبت المعاملة، refresh تعيد قراءة قيمه.
    def _save(self, entity: ModelT) -> ModelT:
        self.db.add(entity)
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        self.db.refresh(entity)
        return entity

    def _update(self, entity_id: int, values: dict[str, Any]) -> ModelT | None:
        entity = self.get_by_id(entity_id)
        if entity is None:
            return None
        # setattr(entity, "full_name", value) تعادل entity.full_name = value.
        for field, value in values.items():
            setattr(entity, field, value)
        return self._save(entity)

    def delete(self, entity_id: int) -> bool:
        entity = self.get_by_id(entity_id)
        if entity is None:
            return False
        self.db.delete(entity)
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return True


def as_dict(entity: Base) -> dict[str, Any]:
    # Related response schemas expect dictionaries, matching the existing API.
    return {column.key: getattr(entity, column.key) for column in entity.__table__.columns}
