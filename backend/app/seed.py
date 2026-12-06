"""Load FICTITIOUS demo data (no real patients).

    python -m app.seed            # from the backend/ folder

Creates the demo account  demo@limbo2.app / LimbO2-demo
and four patients with a few days of StO2 readings, including one patient
whose readings trigger warning and critical alerts.
Running it again does nothing if the demo account already exists.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Measurement, Patient, User
from .security import hash_password
from .validation import evaluate_alerts

DEMO_EMAIL = "demo@limbo2.app"
DEMO_PASSWORD = "LimbO2-demo"

# (code, age, sex, injury, limb, [(hours_after_admission, sto2, contralateral)])
PATIENTS = [
    ("P001", 34, "F", "Closed tibial shaft fracture", "Left anterior leg",
     [(0, 78, 70), (4, 77, 70), (8, 79, 71), (12, 76, 70), (24, 78, 71), (36, 77, 72)]),
    ("P002", 28, "M", "Crush injury, lower leg", "Right anterior leg",
     [(0, 80, 71), (4, 76, 70), (8, 72, 71), (12, 69, 72), (16, 58, 71), (20, 47, 70)]),
    ("P003", 45, "F", "Forearm fracture, post-reduction", "Left forearm",
     [(0, 74, 68), (6, 75, 69), (12, 73, 68), (24, 74, 69)]),
    ("P004", 52, "M", "Popliteal vascular repair", "Right posterior leg",
     [(0, 62, 66), (6, 66, 67), (12, 70, 68), (24, 72, 69)]),
]


def run() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.scalar(select(User).where(User.email == DEMO_EMAIL)):
            print("Demo data already loaded.")
            return
        user = User(
            email=DEMO_EMAIL,
            full_name="Dr. Demo Clinician",
            role="Emergency physician",
            password_hash=hash_password(DEMO_PASSWORD),
        )
        db.add(user)
        db.flush()

        start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(days=2)
        for code, age, sex, injury, limb, readings in PATIENTS:
            p = Patient(owner_id=user.id, code=code, age=age, sex=sex, injury=injury, monitored_limb=limb)
            db.add(p)
            db.flush()
            previous = None
            for hours, sto2, contra in readings:
                alerts = evaluate_alerts(sto2, contra, previous)
                db.add(Measurement(
                    patient_id=p.id,
                    created_by=user.id,
                    measured_at=start + timedelta(hours=hours),
                    site=limb,
                    sto2=sto2,
                    contralateral_sto2=contra,
                    notes="Demo reading",
                    alert_level=alerts.level,
                    alert_messages="\n".join(alerts.messages),
                ))
                previous = sto2
        db.commit()
        print(f"Demo data loaded. Log in with {DEMO_EMAIL} / {DEMO_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    run()
