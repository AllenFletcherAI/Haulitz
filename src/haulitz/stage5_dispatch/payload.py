"""TMS payload conversion — maps canonical RateConfirmation to McLeod/TMW format."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, Field

from haulitz.stage2_extract.schemas import RateConfirmation


# ── TMS Data Models (McLeod/TMW format) ──────────────────────────────────────


class TMSStop(BaseModel):
    stop_sequence: int
    stop_type: str  # PU | DEL
    facility_name: str = ""
    address: str = ""
    city: str = ""
    state: str = ""
    zip_code: str = ""
    appointment_start: str | None = None  # ISO datetime
    appointment_end: str | None = None
    reference_numbers: list[str] = Field(default_factory=list)


class TMSCarrierAssignment(BaseModel):
    mc_number: str
    dot_number: str | None = None
    carrier_name: str = ""
    driver_name: str | None = None
    driver_phone: str | None = None


class TMSBillingLedger(BaseModel):
    line_haul: float
    fuel_surcharge: float = 0.0
    accessorials: list[dict] = Field(default_factory=list)  # [{code, description, amount}]
    total_charges: float
    payment_terms: str | None = None


class TMSLoadOrder(BaseModel):
    """McLeod/TMW-format load order payload."""

    load_id: str
    reference_number: str | None = None
    equipment_type: str = ""
    commodity: str | None = None
    weight_lbs: float | None = None
    stops: list[TMSStop] = Field(default_factory=list)
    carrier: TMSCarrierAssignment
    billing: TMSBillingLedger
    special_instructions: str | None = None
    created_at: str = ""  # ISO datetime


# ── Conversion ────────────────────────────────────────────────────────────────


def _build_appointment_iso(date_str: str | None, time_str: str | None) -> str | None:
    """Combine ISO date + HH:MM time into a single ISO-8601 datetime string."""
    if not date_str:
        return None
    if time_str:
        return f"{date_str}T{time_str}:00"
    return f"{date_str}T00:00:00"


def build_tms_payload(rc: RateConfirmation) -> TMSLoadOrder:
    """Convert a RateConfirmation into a TMS-ready load order."""

    # Map stops
    stops: list[TMSStop] = []
    for stop in rc.stops:
        stop_type_code = "PU" if stop.stop_type and stop.stop_type.value == "pickup" else "DEL"
        stops.append(
            TMSStop(
                stop_sequence=stop.stop_number,
                stop_type=stop_type_code,
                facility_name=stop.facility_name or "",
                address=stop.address or "",
                city=stop.city or "",
                state=stop.state or "",
                zip_code=stop.zip_code or "",
                appointment_start=_build_appointment_iso(stop.appointment_date, stop.appointment_time_start),
                appointment_end=_build_appointment_iso(stop.appointment_date, stop.appointment_time_end),
                reference_numbers=stop.reference_numbers,
            )
        )

    # Carrier assignment
    carrier = TMSCarrierAssignment(
        mc_number=(rc.carrier.mc_number if rc.carrier and rc.carrier.mc_number else "UNKNOWN"),
        dot_number=(rc.carrier.dot_number if rc.carrier else None),
        carrier_name=(rc.carrier.company_name if rc.carrier and rc.carrier.company_name else "UNKNOWN"),
    )

    # Billing ledger
    accessorial_dicts = [
        {
            "code": acc.code or "MISC",
            "description": acc.description or acc.code or "Accessorial",
            "amount": acc.amount or 0.0,
        }
        for acc in rc.accessorials
    ]

    billing = TMSBillingLedger(
        line_haul=rc.line_haul_rate or 0.0,
        fuel_surcharge=rc.fuel_surcharge or 0.0,
        accessorials=accessorial_dicts,
        total_charges=rc.total_rate or 0.0,
        payment_terms=rc.payment_terms,
    )

    return TMSLoadOrder(
        load_id=str(uuid.uuid4()),
        reference_number=rc.load_number,
        equipment_type=rc.equipment_type.value if rc.equipment_type else "UNKNOWN",
        commodity=rc.commodity,
        weight_lbs=rc.weight_lbs,
        stops=stops,
        carrier=carrier,
        billing=billing,
        special_instructions=rc.special_instructions,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
