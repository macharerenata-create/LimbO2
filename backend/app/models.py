from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Healthcare professional who uses LimbO2."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(60), default="clinician")
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    patients: Mapped[list["Patient"]] = relationship(back_populates="owner")


class Patient(Base):
    """A monitored patient. Only a pseudonymous code is stored, never a name."""

    __tablename__ = "patients"
    __table_args__ = (UniqueConstraint("owner_id", "code", name="uq_patient_code_per_user"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(30))
    age: Mapped[int] = mapped_column(Integer)
    sex: Mapped[str] = mapped_column(String(1))  # F / M / O
    injury: Mapped[str] = mapped_column(String(200), default="")
    monitored_limb: Mapped[str] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    owner: Mapped[User] = relationship(back_populates="patients")
    measurements: Mapped[list["Measurement"]] = relationship(
        back_populates="patient",
        cascade="all, delete-orphan",
        # Ties (same minute) are broken by entry order
        order_by="[Measurement.measured_at, Measurement.id]",
    )


class Measurement(Base):
    """One tissue-oxygenation (StO2) reading of the monitored limb."""

    __tablename__ = "measurements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    site: Mapped[str] = mapped_column(String(60))
    sto2: Mapped[float] = mapped_column(Float)
    contralateral_sto2: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    # Highest alert level computed by the health rules: normal / warning / critical
    alert_level: Mapped[str] = mapped_column(String(10), default="normal")
    # Alert messages, joined with "\n"
    alert_messages: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    patient: Mapped[Patient] = relationship(back_populates="measurements")
