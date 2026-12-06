from datetime import datetime, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import Measurement, Patient, User
from .schemas import MeasurementOut
from .security import decode_access_token

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if creds is None:
        raise unauthorized
    user_id = decode_access_token(creds.credentials)
    if user_id is None:
        raise unauthorized
    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user


def get_owned_patient(patient_id: int, user: User, db: Session) -> Patient:
    """Access control: users only see their own patients."""
    patient = db.get(Patient, patient_id)
    if patient is None or patient.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Patient not found.")
    return patient


def as_utc(dt: datetime) -> datetime:
    """SQLite drops time zones; treat naive datetimes as UTC."""
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def measurement_out(m: Measurement) -> MeasurementOut:
    return MeasurementOut(
        id=m.id,
        patient_id=m.patient_id,
        measured_at=as_utc(m.measured_at),
        site=m.site,
        sto2=m.sto2,
        contralateral_sto2=m.contralateral_sto2,
        notes=m.notes or "",
        alert_level=m.alert_level,
        alerts=[a for a in (m.alert_messages or "").split("\n") if a],
        created_at=as_utc(m.created_at),
    )
