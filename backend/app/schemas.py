"""Request / response models (Pydantic). They validate the *format* of the
data; the clinical range rules live in validation.py."""
import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

LIMB_SITES = [
    "Left anterior leg",
    "Right anterior leg",
    "Left posterior leg",
    "Right posterior leg",
    "Left thigh",
    "Right thigh",
    "Left forearm",
    "Right forearm",
    "Left foot",
    "Right foot",
]

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------- Auth ----------
class UserCreate(BaseModel):
    email: str = Field(max_length=255)
    full_name: str = Field(min_length=2, max_length=120)
    role: str = Field(default="clinician", max_length=60)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not _EMAIL_RE.match(v):
            raise ValueError("Invalid email address.")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Patients ----------
class PatientIn(BaseModel):
    code: str = Field(min_length=1, max_length=30, description="Pseudonymous code, e.g. P001")
    age: int = Field(ge=0, le=120)
    sex: Literal["F", "M", "O"]
    injury: str = Field(default="", max_length=200)
    monitored_limb: str

    @field_validator("code")
    @classmethod
    def clean_code(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("monitored_limb")
    @classmethod
    def check_limb(cls, v: str) -> str:
        if v not in LIMB_SITES:
            raise ValueError(f"monitored_limb must be one of: {', '.join(LIMB_SITES)}")
        return v


class PatientOut(PatientIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    last_measurement_at: datetime | None = None
    last_sto2: float | None = None
    last_alert_level: str | None = None
    measurement_count: int = 0


# ---------- Measurements ----------
class MeasurementIn(BaseModel):
    measured_at: datetime
    site: str
    # Range is checked in validation.py so the error message is clinical
    sto2: float = Field(description="Tissue oxygen saturation of the monitored limb, %")
    contralateral_sto2: float | None = Field(
        default=None, description="StO2 of the uninjured limb (internal control), %"
    )
    notes: str = Field(default="", max_length=1000)

    @field_validator("site")
    @classmethod
    def check_site(cls, v: str) -> str:
        if v not in LIMB_SITES:
            raise ValueError(f"site must be one of: {', '.join(LIMB_SITES)}")
        return v


class MeasurementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    measured_at: datetime
    site: str
    sto2: float
    contralateral_sto2: float | None
    notes: str
    alert_level: str
    alerts: list[str]
    created_at: datetime


class DashboardOut(BaseModel):
    patients: int
    measurements: int
    critical_alerts: int
    warning_alerts: int
    recent_alerts: list[dict]
