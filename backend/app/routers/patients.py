from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import as_utc, get_current_user, get_owned_patient
from ..models import Patient, User
from ..schemas import LIMB_SITES, PatientIn, PatientOut

router = APIRouter(prefix="/api/patients", tags=["patients"])


def patient_out(p: Patient) -> PatientOut:
    last = p.measurements[-1] if p.measurements else None  # ordered by measured_at
    return PatientOut(
        id=p.id,
        code=p.code,
        age=p.age,
        sex=p.sex,
        injury=p.injury,
        monitored_limb=p.monitored_limb,
        created_at=as_utc(p.created_at),
        last_measurement_at=as_utc(last.measured_at) if last else None,
        last_sto2=last.sto2 if last else None,
        last_alert_level=last.alert_level if last else None,
        measurement_count=len(p.measurements),
    )


@router.get("/limb-sites", response_model=list[str])
def limb_sites():
    return LIMB_SITES


@router.get("", response_model=list[PatientOut])
def list_patients(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patients = db.scalars(
        select(Patient).where(Patient.owner_id == user.id).order_by(Patient.code)
    ).all()
    return [patient_out(p) for p in patients]


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    data: PatientIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    exists = db.scalar(
        select(Patient).where(Patient.owner_id == user.id, Patient.code == data.code)
    )
    if exists:
        raise HTTPException(status_code=409, detail=f"Patient code {data.code} already exists.")
    patient = Patient(owner_id=user.id, **data.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient_out(patient)


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(
    patient_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return patient_out(get_owned_patient(patient_id, user, db))


@router.put("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: int,
    data: PatientIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = get_owned_patient(patient_id, user, db)
    clash = db.scalar(
        select(Patient).where(
            Patient.owner_id == user.id, Patient.code == data.code, Patient.id != patient_id
        )
    )
    if clash:
        raise HTTPException(status_code=409, detail=f"Patient code {data.code} already exists.")
    for key, value in data.model_dump().items():
        setattr(patient, key, value)
    db.commit()
    db.refresh(patient)
    return patient_out(patient)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    db.delete(get_owned_patient(patient_id, user, db))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
