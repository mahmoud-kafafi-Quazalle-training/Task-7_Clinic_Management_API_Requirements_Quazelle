from __future__ import annotations
from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Doctor(Base):
    __tablename__ = "doctors"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column()
    email: Mapped[str] = mapped_column()
    phone: Mapped[str] = mapped_column()
    specialty_id: Mapped[int] = mapped_column(ForeignKey("specialties.id", ondelete="RESTRICT"))
    years_of_experience: Mapped[int] = mapped_column()
    is_available: Mapped[bool] = mapped_column()

    __table_args__ = (
        CheckConstraint("years_of_experience >= 0", name="ck_doctors_experience"),
        CheckConstraint("is_available IN (0, 1)", name="ck_doctors_available"),
        {"sqlite_autoincrement": True},
    )
    specialty: Mapped["Specialty"] = relationship(back_populates="doctors")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="doctor", passive_deletes="all")
