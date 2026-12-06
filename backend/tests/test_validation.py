"""Unit tests for the health rules (no database or server needed)."""
from datetime import datetime, timedelta, timezone

from app.validation import CRITICAL, NORMAL, WARNING, evaluate_alerts, validate_measurement

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


# ---------- Hard rules (reject) ----------
def test_valid_measurement_has_no_errors():
    assert validate_measurement(72, 70, NOW - timedelta(hours=1), now=NOW) == []


def test_sto2_above_100_is_rejected():
    errors = validate_measurement(140, None, NOW, now=NOW)
    assert any("between 0 and 100" in e for e in errors)


def test_negative_sto2_is_rejected():
    assert validate_measurement(-5, None, NOW, now=NOW)


def test_contralateral_out_of_range_is_rejected():
    errors = validate_measurement(70, 250, NOW, now=NOW)
    assert any("Contralateral" in e for e in errors)


def test_future_date_is_rejected():
    errors = validate_measurement(70, None, NOW + timedelta(hours=2), now=NOW)
    assert any("future" in e for e in errors)


def test_small_clock_skew_is_tolerated():
    assert validate_measurement(70, None, NOW + timedelta(minutes=2), now=NOW) == []


def test_boundaries_are_valid():
    assert validate_measurement(0, 100, NOW, now=NOW) == []


# ---------- Alert rules (save + flag) ----------
def test_normal_reading_has_no_alert():
    r = evaluate_alerts(78, 70, 77)
    assert r.level == NORMAL and r.messages == []


def test_loss_of_hyperaemic_differential_is_critical():
    r = evaluate_alerts(65, 70)  # 5 points below the control limb
    assert r.level == CRITICAL
    assert "contralateral" in r.messages[0]


def test_deficit_of_exactly_3_points_is_not_critical():
    assert evaluate_alerts(67, 70).level == NORMAL


def test_low_absolute_value_is_warning():
    r = evaluate_alerts(45)
    assert r.level == WARNING


def test_sudden_drop_is_warning():
    r = evaluate_alerts(60, previous_sto2=72)
    assert r.level == WARNING
    assert "fell 12.0 points" in r.messages[0]


def test_multiple_alerts_keep_highest_level():
    r = evaluate_alerts(47, 70, 58)  # critical deficit + low value + drop
    assert r.level == CRITICAL
    assert len(r.messages) == 3
