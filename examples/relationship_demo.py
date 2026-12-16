"""Standalone One-to-One and Many-to-Many examples. No clinic schema changes.
Run: python examples/relationship_demo.py
"""
from __future__ import annotations
from sqlalchemy import Column, ForeignKey, Table, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session


class DemoBase(DeclarativeBase):
    pass


doctor_clinics = Table(
    "doctor_clinics", DemoBase.metadata,
    Column("doctor_id", ForeignKey("demo_doctors.id"), primary_key=True),
    Column("clinic_id", ForeignKey("demo_clinics.id"), primary_key=True),
)


class DemoDoctor(DemoBase):
    __tablename__ = "demo_doctors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    # Optional single object plus UNIQUE on the foreign key enforces One-to-One.
    profile: Mapped[DoctorProfile | None] = relationship(back_populates="doctor")
    clinics: Mapped[list[Clinic]] = relationship(secondary=doctor_clinics, back_populates="doctors")


class DoctorProfile(DemoBase):
    __tablename__ = "doctor_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("demo_doctors.id"), unique=True)
    biography: Mapped[str]
    doctor: Mapped[DemoDoctor] = relationship(back_populates="profile")


class Clinic(DemoBase):
    __tablename__ = "demo_clinics"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    doctors: Mapped[list[DemoDoctor]] = relationship(secondary=doctor_clinics, back_populates="clinics")


if __name__ == "__main__":
    engine = create_engine("sqlite:///:memory:")
    DemoBase.metadata.create_all(engine)
    with Session(engine) as db:
        doctor = DemoDoctor(name="Ahmad", profile=DoctorProfile(biography="Cardiologist"))
        doctor.clinics = [Clinic(name="Ramallah"), Clinic(name="Nablus")]
        db.add(doctor)
        db.commit()
        print(doctor.profile.biography)
        print([clinic.name for clinic in doctor.clinics])
