from __future__ import annotations
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Specialty(Base):
    __tablename__ = "specialties"
    __table_args__ = {"sqlite_autoincrement": True}
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    description: Mapped[str] = mapped_column()

    doctors: Mapped[list["Doctor"]] = relationship(back_populates="specialty", passive_deletes="all")
