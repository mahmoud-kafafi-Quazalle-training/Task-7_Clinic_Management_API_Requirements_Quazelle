from sqlalchemy import select
from sqlalchemy.orm import Session


class Repository:
    """Shared persistence operations; services keep the business rules."""
    model = None

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, entity_id):
        return self.db.get(self.model, entity_id)

    def _list(self, statement, limit, offset):
        return list(self.db.scalars(statement.order_by(self.model.id).limit(limit).offset(offset)))

    def get_all(self, limit, offset):
        return self._list(select(self.model), limit, offset)

    def _save(self, entity):
        self.db.add(entity)
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        self.db.refresh(entity)
        return entity

    def _update(self, entity_id, values):
        entity = self.get_by_id(entity_id)
        if entity is None:
            return None
        for field, value in values.items():
            setattr(entity, field, value)
        return self._save(entity)

    def delete(self, entity_id):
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


def as_dict(entity):
    # Related response schemas expect dictionaries, matching the existing API.
    return {column.key: getattr(entity, column.key) for column in entity.__table__.columns}
