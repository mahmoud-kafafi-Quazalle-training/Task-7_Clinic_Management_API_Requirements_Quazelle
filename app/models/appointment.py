from __future__ import annotations
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id", ondelete="RESTRICT"))
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"))
    appointment_date: Mapped[str] = mapped_column()
    appointment_time: Mapped[str] = mapped_column()
    reason: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column()

    __table_args__ = (
        UniqueConstraint("doctor_id", "appointment_date", "appointment_time", name="uq_doctor_slot"),
        UniqueConstraint("patient_id", "appointment_date", "appointment_time", name="uq_patient_slot"),
        CheckConstraint("status IN ('Pending', 'Confirmed', 'Completed', 'Cancelled')", name="ck_appointment_status"),
        {"sqlite_autoincrement": True},
    )
    doctor: Mapped["Doctor"] = relationship(back_populates="appointments")
    patient: Mapped["Patient"] = relationship(back_populates="appointments")
