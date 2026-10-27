"""Freight sanity-check rules engine.

Each check function takes a RateConfirmation and returns an AuditCheck
result with explicit requirements and observed metrics.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from haulitz.config import settings
from haulitz.stage2_extract.schemas import EquipmentType, RateConfirmation


class AuditCheck(BaseModel):
    """Result of a single audit check."""

    check_name: str
    passed: bool
    requirement: str = "PASS"
    observed_value: str = "N/A"
    severity: str = "error"  # error | warning | info
    message: str = ""


# ── Individual check functions ────────────────────────────────────────────────


def check_weight(rc: RateConfirmation) -> AuditCheck:
    """Weight must not exceed federal bridge-law limit."""
    req = f"<= {settings.max_weight_lbs:,} lbs"
    observed = f"{rc.weight_lbs:,.0f} lbs" if rc.weight_lbs is not None else "NOT SPECIFIED"

    if rc.weight_lbs is not None and rc.weight_lbs > settings.max_weight_lbs:
        return AuditCheck(
            check_name="weight_limit",
            passed=False,
            requirement=req,
            observed_value=observed,
            message=f"Weight {rc.weight_lbs:,.0f} lbs exceeds max {settings.max_weight_lbs:,} lbs",
        )
    return AuditCheck(
        check_name="weight_limit",
        passed=True,
        requirement=req,
        observed_value=observed,
        message="Weight within limits",
    )


def check_rate_math(rc: RateConfirmation) -> AuditCheck:
    """line_haul + fuel_surcharge + Σ accessorials ≈ total_rate (±$1.00)."""
    lh = rc.line_haul_rate or 0.0
    fs = rc.fuel_surcharge or 0.0
    acc_total = sum(a.amount for a in rc.accessorials if a.amount is not None)
    calculated = lh + fs + acc_total
    total = rc.total_rate

    req = "Line + Fuel + Acc == Total"
    observed = f"Calc: ${calculated:,.2f} | Stated: ${total:,.2f}" if total is not None else f"Calc: ${calculated:,.2f} (No Total)"

    if total is None:
        return AuditCheck(
            check_name="rate_math",
            passed=True,
            requirement=req,
            observed_value=observed,
            severity="warning",
            message="Total rate not provided — skipping math check",
        )

    if abs(calculated - total) > 1.00:
        return AuditCheck(
            check_name="rate_math",
            passed=False,
            requirement=req,
            observed_value=observed,
            message=f"Math mismatch: calculated ${calculated:,.2f}, stated total ${total:,.2f}",
        )
    return AuditCheck(
        check_name="rate_math",
        passed=True,
        requirement=req,
        observed_value=f"${total:,.2f} (BALANCED)",
        message="Rate math verified",
    )


def check_stop_sequence(rc: RateConfirmation) -> AuditCheck:
    """First stop must be pickup, last must be delivery, dates must be chronological."""
    req = "First=Pickup, Last=Delivery, Chronological"
    stop_count = len(rc.stops) if rc.stops else 0

    if not rc.stops or stop_count < 2:
        return AuditCheck(
            check_name="stop_sequence",
            passed=False,
            requirement=req,
            observed_value=f"{stop_count} stop(s) found",
            message="Fewer than 2 stops defined",
        )

    first = rc.stops[0]
    last = rc.stops[-1]
    f_type = first.stop_type.value if hasattr(first.stop_type, "value") else str(first.stop_type or "")
    l_type = last.stop_type.value if hasattr(last.stop_type, "value") else str(last.stop_type or "")
    observed_types = f"{stop_count} stops: Start={f_type.upper() or 'N/A'}, End={l_type.upper() or 'N/A'}"

    if "pick" not in f_type.lower():
        return AuditCheck(
            check_name="stop_sequence",
            passed=False,
            requirement=req,
            observed_value=observed_types,
            message="First stop is not a pickup",
        )
    if "deliv" not in l_type.lower():
        return AuditCheck(
            check_name="stop_sequence",
            passed=False,
            requirement=req,
            observed_value=observed_types,
            message="Last stop is not a delivery",
        )

    # Chronological date check
    prev_date: datetime | None = None
    for stop in rc.stops:
        if stop.appointment_date:
            try:
                current = datetime.fromisoformat(stop.appointment_date)
                if prev_date and current < prev_date:
                    return AuditCheck(
                        check_name="stop_sequence",
                        passed=False,
                        requirement=req,
                        observed_value=f"Non-chronological at Stop #{stop.stop_number} ({stop.appointment_date})",
                        message=f"Non-chronological: stop {stop.stop_number} date before prior stop",
                    )
                prev_date = current
            except ValueError:
                pass

    return AuditCheck(
        check_name="stop_sequence",
        passed=True,
        requirement=req,
        observed_value=f"{stop_count} stops (VALID ORDER)",
        message="Stop sequence valid",
    )


def check_required_fields(rc: RateConfirmation) -> AuditCheck:
    """Critical fields must be present: load_number, broker, carrier, ≥2 stops, total_rate."""
    req = "Load#, Broker, Carrier, Stops>=2, Rate"
    missing: list[str] = []
    if not rc.load_number:
        missing.append("load_number")
    if not rc.broker:
        missing.append("broker")
    if not rc.carrier:
        missing.append("carrier")
    if not rc.stops or len(rc.stops) < 2:
        missing.append("stops<2")
    if rc.total_rate is None:
        missing.append("total_rate")

    if missing:
        return AuditCheck(
            check_name="required_fields",
            passed=False,
            requirement=req,
            observed_value=f"Missing: {', '.join(missing)}",
            message=f"Missing: {', '.join(missing)}",
        )
    return AuditCheck(
        check_name="required_fields",
        passed=True,
        requirement=req,
        observed_value="ALL PRESENT",
        message="All required fields present",
    )


def check_equipment_temp(rc: RateConfirmation) -> AuditCheck:
    """Reefer loads must have temperature requirements specified."""
    eq_type = rc.equipment_type.value if hasattr(rc.equipment_type, "value") else str(rc.equipment_type or "")
    is_reefer = "reefer" in eq_type.lower() or "refrig" in eq_type.lower()
    req = "Range required for Reefer"

    if is_reefer:
        if not rc.temperature:
            return AuditCheck(
                check_name="reefer_temp",
                passed=False,
                requirement=req,
                observed_value="REEFER (No Temp Clause)",
                message="Reefer equipment requires temperature specifications",
            )
        min_t = rc.temperature.min_temp_f
        max_t = rc.temperature.max_temp_f
        if min_t is None and max_t is None:
            return AuditCheck(
                check_name="reefer_temp",
                passed=False,
                requirement=req,
                observed_value="REEFER (Unspecified Range)",
                severity="warning",
                message="Reefer temperature range not specified",
            )
        return AuditCheck(
            check_name="reefer_temp",
            passed=True,
            requirement=req,
            observed_value=f"{min_t}°F to {max_t}°F",
            message="Temperature requirements satisfied",
        )

    return AuditCheck(
        check_name="reefer_temp",
        passed=True,
        requirement="N/A (Dry Freight)",
        observed_value=f"{eq_type.upper() or 'DRY VAN'} (EXEMPT)",
        message="Non-refrigerated freight exempt",
    )


def run_all_freight_checks(rc: RateConfirmation) -> list[AuditCheck]:
    """Execute all freight sanity checks and return the results."""
    return [
        check_weight(rc),
        check_rate_math(rc),
        check_stop_sequence(rc),
        check_required_fields(rc),
        check_equipment_temp(rc),
    ]