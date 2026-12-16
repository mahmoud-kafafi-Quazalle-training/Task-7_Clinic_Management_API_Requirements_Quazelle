from __future__ import annotations
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = {"sqlite_autoincrement": True}
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column()
    email: Mapped[str] = mapped_column()
    phone: Mapped[str] = mapped_column()
    date_of_birth: Mapped[str] = mapped_column()
    gender: Mapped[str] = mapped_column()

    appointments: Mapped[list["Appointment"]] = relationship(back_populates="patient", passive_deletes="all")
