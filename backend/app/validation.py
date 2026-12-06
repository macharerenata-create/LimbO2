"""Health validation rules for tissue-oxygenation (StO2) measurements.

This module has NO web or database dependencies, so the rules can be unit
tested on their own (see tests/test_validation.py).

Two kinds of rules:

1. HARD RULES -> the measurement is rejected (HTTP 422).
   Physically impossible or inconsistent data never reaches the database.

2. ALERT RULES -> the measurement is saved, but flagged for the clinician.
   LimbO2 complements, it does NOT replace, clinical assessment: alerts are
   prompts to re-examine the patient, not diagnoses.

Clinical basis (to be confirmed with the project's clinical advisors):
- NIRS StO2 is a percentage (0-100 %).
- The patient's uninjured (contralateral) limb is used as an internal control.
  Injured limbs are normally hyperaemic (higher StO2 than the control limb);
  when the injured limb falls more than ~3 points BELOW the control limb, the
  "hyperaemic differential" is lost, which warrants heightened surveillance
  for acute compartment syndrome (Shuler et al., Bone Joint J 2018;
  100-B(6):787-797).
- A sudden drop between consecutive readings and a low absolute value are
  additional, configurable warning signs.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

# ---- Hard limits ---------------------------------------------------------
STO2_MIN = 0.0
STO2_MAX = 100.0
MAX_FUTURE_SKEW = timedelta(minutes=5)  # tolerate small clock differences

# ---- Alert thresholds (configurable) ------------------------------------
CONTRALATERAL_DEFICIT_CRITICAL = 3.0  # injured limb this many points below control
LOW_STO2_WARNING = 50.0               # absolute StO2 below this value (illustrative)
DROP_WARNING = 10.0                   # fall vs. previous reading of the same site

NORMAL, WARNING, CRITICAL = "normal", "warning", "critical"
_LEVEL_ORDER = {NORMAL: 0, WARNING: 1, CRITICAL: 2}


@dataclass
class AlertResult:
    level: str = NORMAL
    messages: list[str] = field(default_factory=list)

    def raise_to(self, level: str, message: str) -> None:
        self.messages.append(message)
        if _LEVEL_ORDER[level] > _LEVEL_ORDER[self.level]:
            self.level = level


def validate_measurement(
    sto2: float,
    contralateral_sto2: float | None,
    measured_at: datetime,
    now: datetime | None = None,
) -> list[str]:
    """Return a list of hard-rule violations (empty list = valid)."""
    errors: list[str] = []
    now = now or datetime.now(timezone.utc)

    if sto2 is None:
        errors.append("StO2 value is required.")
    elif not (STO2_MIN <= sto2 <= STO2_MAX):
        errors.append(
            f"StO2 must be between {STO2_MIN:g} and {STO2_MAX:g} % (received {sto2:g})."
        )

    if contralateral_sto2 is not None and not (STO2_MIN <= contralateral_sto2 <= STO2_MAX):
        errors.append(
            f"Contralateral StO2 must be between {STO2_MIN:g} and {STO2_MAX:g} % "
            f"(received {contralateral_sto2:g})."
        )

    if measured_at.tzinfo is None:
        measured_at = measured_at.replace(tzinfo=timezone.utc)
    if measured_at > now + MAX_FUTURE_SKEW:
        errors.append("Measurement date/time cannot be in the future.")

    return errors


def evaluate_alerts(
    sto2: float,
    contralateral_sto2: float | None = None,
    previous_sto2: float | None = None,
) -> AlertResult:
    """Compute the alert level for a valid measurement."""
    result = AlertResult()

    if contralateral_sto2 is not None:
        deficit = contralateral_sto2 - sto2
        if deficit > CONTRALATERAL_DEFICIT_CRITICAL:
            result.raise_to(
                CRITICAL,
                f"Monitored limb is {deficit:.1f} points below the contralateral limb "
                f"(loss of hyperaemic differential). Re-assess the patient now.",
            )

    if sto2 < LOW_STO2_WARNING:
        result.raise_to(
            WARNING,
            f"Low tissue oxygenation: StO2 {sto2:.1f} % (< {LOW_STO2_WARNING:g} %).",
        )

    if previous_sto2 is not None:
        drop = previous_sto2 - sto2
        if drop >= DROP_WARNING:
            result.raise_to(
                WARNING,
                f"StO2 fell {drop:.1f} points since the previous reading "
                f"({previous_sto2:.1f} -> {sto2:.1f} %).",
            )

    return result
