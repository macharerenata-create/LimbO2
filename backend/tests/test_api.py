"""End-to-end API tests: register -> login -> patient -> measurement -> alerts.

Uses a temporary SQLite database, so it never touches real data.
"""
import os
import tempfile
from datetime import datetime, timedelta, timezone

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_tmp, 'test.db')}"
os.environ["FRONTEND_DIST"] = os.path.join(_tmp, "no-frontend")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def auth(client):
    r = client.post("/api/auth/register", json={
        "email": "Nurse@Test.com", "full_name": "Test Nurse", "password": "secret-123",
    })
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _iso(hours_ago: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(hours=hours_ago)).isoformat()


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_login_and_me(client, auth):
    r = client.post("/api/auth/login", json={"email": "nurse@test.com", "password": "secret-123"})
    assert r.status_code == 200
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"})
    assert me.json()["email"] == "nurse@test.com"


def test_wrong_password_rejected(client, auth):
    r = client.post("/api/auth/login", json={"email": "nurse@test.com", "password": "nope-nope"})
    assert r.status_code == 401


def test_duplicate_email_rejected(client, auth):
    r = client.post("/api/auth/register", json={
        "email": "nurse@test.com", "full_name": "Other", "password": "secret-123",
    })
    assert r.status_code == 409


def test_endpoints_require_login(client):
    assert client.get("/api/patients").status_code == 401


def test_full_flow(client, auth):
    r = client.post("/api/patients", headers=auth, json={
        "code": "p100", "age": 30, "sex": "M", "injury": "Tibial fracture",
        "monitored_limb": "Left anterior leg",
    })
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    assert r.json()["code"] == "P100"

    # Normal reading
    r = client.post(f"/api/patients/{pid}/measurements", headers=auth, json={
        "measured_at": _iso(3), "site": "Left anterior leg", "sto2": 76, "contralateral_sto2": 70,
    })
    assert r.status_code == 201, r.text
    assert r.json()["alert_level"] == "normal"

    # Impossible value -> rejected by the health rule, not saved
    r = client.post(f"/api/patients/{pid}/measurements", headers=auth, json={
        "measured_at": _iso(2), "site": "Left anterior leg", "sto2": 400,
    })
    assert r.status_code == 422
    assert "between 0 and 100" in r.json()["detail"]

    # Risky value -> saved with a critical alert
    r = client.post(f"/api/patients/{pid}/measurements", headers=auth, json={
        "measured_at": _iso(1), "site": "Left anterior leg", "sto2": 60, "contralateral_sto2": 70,
    })
    assert r.status_code == 201
    body = r.json()
    assert body["alert_level"] == "critical"
    assert any("fell 16.0 points" in a for a in body["alerts"])

    hist = client.get(f"/api/patients/{pid}/measurements", headers=auth).json()
    assert [m["sto2"] for m in hist] == [76, 60]

    dash = client.get("/api/dashboard", headers=auth).json()
    assert dash["critical_alerts"] == 1 and dash["measurements"] == 2

    csv_text = client.get(f"/api/patients/{pid}/measurements/export", headers=auth).text
    assert csv_text.startswith("patient_code") and "P100" in csv_text


def test_users_cannot_see_other_users_patients(client, auth):
    pid = client.get("/api/patients", headers=auth).json()[0]["id"]
    other = client.post("/api/auth/register", json={
        "email": "other@test.com", "full_name": "Other Doc", "password": "secret-456",
    }).json()["access_token"]
    r = client.get(f"/api/patients/{pid}", headers={"Authorization": f"Bearer {other}"})
    assert r.status_code == 404


def test_drop_detected_when_readings_share_the_same_minute(client, auth):
    """Regression test for the bug found in user testing (U2)."""
    pid = client.post("/api/patients", headers=auth, json={
        "code": "P200", "age": 73, "sex": "F", "monitored_limb": "Right anterior leg",
    }).json()["id"]
    same_minute = datetime.now(timezone.utc).replace(second=0, microsecond=0) - timedelta(hours=1)
    for value in (76, 34):
        r = client.post(f"/api/patients/{pid}/measurements", headers=auth, json={
            "measured_at": same_minute.isoformat(), "site": "Right anterior leg", "sto2": value,
        })
        assert r.status_code == 201
    assert any("fell 42.0 points" in a for a in r.json()["alerts"])
    hist = client.get(f"/api/patients/{pid}/measurements", headers=auth).json()
    assert [m["sto2"] for m in hist] == [76, 34]  # entry order kept
