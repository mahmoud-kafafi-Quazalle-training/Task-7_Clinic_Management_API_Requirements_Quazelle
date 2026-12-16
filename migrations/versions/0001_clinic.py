"""Initial clinic schema. Does not import live models: history stays reproducible."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


# Apply this database schema version.
def upgrade():
    op.create_table("specialties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sqlite_autoincrement=True)
    op.create_table("doctors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("phone", sa.String(), nullable=False),
        sa.Column("specialty_id", sa.Integer(), sa.ForeignKey("specialties.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("years_of_experience", sa.Integer(), nullable=False),
        sa.Column("is_available", sa.Boolean(), nullable=False),
        sa.CheckConstraint("years_of_experience >= 0", name="ck_doctors_experience"),
        sa.CheckConstraint("is_available IN (0, 1)", name="ck_doctors_available"),
        sqlite_autoincrement=True)
    op.create_table("patients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("phone", sa.String(), nullable=False),
        sa.Column("date_of_birth", sa.String(), nullable=False),
        sa.Column("gender", sa.String(), nullable=False),
        sqlite_autoincrement=True)
    op.create_table("appointments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("doctor_id", sa.Integer(), sa.ForeignKey("doctors.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("patient_id", sa.Integer(), sa.ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("appointment_date", sa.String(), nullable=False),
        sa.Column("appointment_time", sa.String(), nullable=False),
        sa.Column("reason", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.CheckConstraint("status IN ('Pending', 'Confirmed', 'Completed', 'Cancelled')", name="ck_appointment_status"),
        sa.UniqueConstraint("doctor_id", "appointment_date", "appointment_time", name="uq_doctor_slot"),
        sa.UniqueConstraint("patient_id", "appointment_date", "appointment_time", name="uq_patient_slot"),
        sqlite_autoincrement=True)


# Undo this schema version. This may remove tables and data.
def downgrade():
    for table in ("appointments", "patients", "doctors", "specialties"):
        op.drop_table(table)
