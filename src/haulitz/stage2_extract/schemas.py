"""Pydantic domain models for rate confirmation extraction.

These schemas are the canonical data contract shared across all five pipeline
stages — extraction writes them, audit reads them, dispatch serialises them
to the TMS payload.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


# ── Enums ─────────────────────────────────────────────────────────────────────


class EquipmentType(str, Enum):
    DRY_VAN = "dry_van"
    REEFER = "reefer"
    FLATBED = "flatbed"
    STEP_DECK = "step_deck"
    CONESTOGA = "conestoga"
    POWER_ONLY = "power_only"
    OTHER = "other"


class StopType(str, Enum):
    PICKUP = "pickup"
    DELIVERY = "delivery"


# ── Nested Sub-models ─────────────────────────────────────────────────────────


class PartyInfo(BaseModel):
    """Broker or carrier entity."""

    company_name: str | None = None
    mc_number: str | None = None
    dot_number: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None


class StopInfo(BaseModel):
    """A single pickup or delivery stop in the load manifest."""

    stop_number: int = 1
    stop_type: StopType | None = None
    facility_name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None
    appointment_date: str | None = None  # ISO-8601 date string
    appointment_time_start: str | None = None  # HH:MM (24-h)
    appointment_time_end: str | None = None  # HH:MM (24-h)
    reference_numbers: list[str] = Field(default_factory=list)
    special_instructions: str | None = None


class AccessorialCharge(BaseModel):
    """A single accessorial / ancillary charge."""

    code: str | None = None
    description: str | None = None
    amount: float | None = None
    unit: str | None = None  # flat | per_mile | per_hour | per_day


class DetentionRules(BaseModel):
    """Detention / demurrage rules embedded in the rate confirmation."""

    free_time_minutes: int | None = None
    rate_per_hour: float | None = None
    max_charge: float | None = None


class TemperatureRequirements(BaseModel):
    """Reefer temperature specifications."""

    min_temp_f: float | None = None
    max_temp_f: float | None = None
    continuous_monitoring: bool = False


class PenaltyClause(BaseModel):
    """Penalty or liquidated-damages clause."""

    description: str | None = None
    amount: float | None = None
    condition: str | None = None


# ── Core Extraction Schema ────────────────────────────────────────────────────


class RateConfirmation(BaseModel):
    """Canonical rate-confirmation document model.

    Every field is Optional because extraction is best-effort; missing data
    is flagged via confidence scores rather than validation errors.
    """

    load_number: str | None = None
    reference_number: str | None = None

    # Parties
    broker: PartyInfo | None = None
    carrier: PartyInfo | None = None

    # Freight description
    equipment_type: EquipmentType | None = None
    commodity: str | None = None
    weight_lbs: float | None = None
    pieces: int | None = None
    pallet_count: int | None = None

    # Stops
    stops: list[StopInfo] = Field(default_factory=list)

    # Financials
    line_haul_rate: float | None = None
    fuel_surcharge: float | None = None
    accessorials: list[AccessorialCharge] = Field(default_factory=list)
    total_rate: float | None = None

    # Special terms
    detention: DetentionRules | None = None
    temperature: TemperatureRequirements | None = None
    penalties: list[PenaltyClause] = Field(default_factory=list)

    special_instructions: str | None = None
    payment_terms: str | None = None


# ── Confidence Scoring ────────────────────────────────────────────────────────


class FieldConfidence(BaseModel):
    """Per-field confidence score produced by the extraction model."""

    field_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    source: str = "gemini"


class ExtractionResult(BaseModel):
    """Complete output of Stage 2: data + confidence envelope."""

    rate_confirmation: RateConfirmation
    field_confidences: list[FieldConfidence] = Field(default_factory=list)
    overall_confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    model_used: str = ""
    extraction_warnings: list[str] = Field(default_factory=list)
