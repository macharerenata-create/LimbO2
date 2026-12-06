import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import as_utc, get_current_user, get_owned_patient, measurement_out
from ..models import Measurement, Patient, User
from ..schemas import DashboardOut, MeasurementIn, MeasurementOut
from ..validation import CRITICAL, WARNING, evaluate_alerts, validate_measurement

router = APIRouter(prefix="/api", tags=["measurements"])


@router.get("/patients/{patient_id}/measurements", response_model=list[MeasurementOut])
def list_measurements(
    patient_id: int,
    site: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = get_owned_patient(patient_id, user, db)
    query = select(Measurement).where(Measurement.patient_id == patient.id)
    if site:
        query = query.where(Measurement.site == site)
    rows = db.scalars(query.order_by(Measurement.measured_at, Measurement.id)).all()
    return [measurement_out(m) for m in rows]


@router.post(
    "/patients/{patient_id}/measurements",
    response_model=MeasurementOut,
    status_code=status.HTTP_201_CREATED,
)
def create_measurement(
    patient_id: int,
    data: MeasurementIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = get_owned_patient(patient_id, user, db)
    measured_at = as_utc(data.measured_at)

    # 1) Hard health rules: reject impossible data
    errors = validate_measurement(data.sto2, data.contralateral_sto2, measured_at)
    if errors:
        raise HTTPException(status_code=422, detail=" ".join(errors))

    # 2) Previous reading of the same site, to detect sudden drops.
    #    "<=" + id: readings entered within the same minute still count
    #    (bug found in user testing: drops of 40+ points were not flagged).
    previous = db.scalar(
        select(Measurement)
        .where(
            Measurement.patient_id == patient.id,
            Measurement.site == data.site,
            Measurement.measured_at <= measured_at,
        )
        .order_by(Measurement.measured_at.desc(), Measurement.id.desc())
        .limit(1)
    )

    # 3) Alert rules: save, but flag for the clinician
    alerts = evaluate_alerts(
        data.sto2, data.contralateral_sto2, previous.sto2 if previous else None
    )

    m = Measurement(
        patient_id=patient.id,
        created_by=user.id,
        measured_at=measured_at,
        site=data.site,
        sto2=round(data.sto2, 1),
        contralateral_sto2=(
            round(data.contralateral_sto2, 1) if data.contralateral_sto2 is not None else None
        ),
        notes=data.notes.strip(),
        alert_level=alerts.level,
        alert_messages="\n".join(alerts.messages),
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return measurement_out(m)


@router.delete("/measurements/{measurement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_measurement(
    measurement_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    m = db.get(Measurement, measurement_id)
    if m is None or m.patient.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Measurement not found.")
    db.delete(m)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/patients/{patient_id}/measurements/export")
def export_csv(
    patient_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    patient = get_owned_patient(patient_id, user, db)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["patient_code", "measured_at_utc", "site", "sto2_percent",
         "contralateral_sto2_percent", "alert_level", "alerts", "notes"]
    )
    for m in patient.measurements:
        writer.writerow([
            patient.code,
            as_utc(m.measured_at).isoformat(),
            m.site,
            m.sto2,
            "" if m.contralateral_sto2 is None else m.contralateral_sto2,
            m.alert_level,
            " | ".join(a for a in (m.alert_messages or "").split("\n") if a),
            m.notes,
        ])
    filename = f"LimbO2_{patient.code}_measurements.csv"
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    owned = select(Patient.id).where(Patient.owner_id == user.id)
    n_patients = db.scalar(select(func.count()).select_from(Patient).where(Patient.owner_id == user.id))
    n_meas = db.scalar(
        select(func.count()).select_from(Measurement).where(Measurement.patient_id.in_(owned))
    )

    def count_level(level: str) -> int:
        return db.scalar(
            select(func.count()).select_from(Measurement).where(
                Measurement.patient_id.in_(owned), Measurement.alert_level == level
            )
        )

    recent = db.scalars(
        select(Measurement)
        .where(Measurement.patient_id.in_(owned), Measurement.alert_level != "normal")
        .order_by(Measurement.measured_at.desc(), Measurement.id.desc())
        .limit(8)
    ).all()

    return DashboardOut(
        patients=n_patients or 0,
        measurements=n_meas or 0,
        critical_alerts=count_level(CRITICAL),
        warning_alerts=count_level(WARNING),
        recent_alerts=[
            {
                "measurement_id": m.id,
                "patient_id": m.patient_id,
                "patient_code": m.patient.code,
                "measured_at": as_utc(m.measured_at).isoformat(),
                "site": m.site,
                "sto2": m.sto2,
                "alert_level": m.alert_level,
                "alerts": [a for a in (m.alert_messages or "").split("\n") if a],
            }
            for m in recent
        ],
    )
