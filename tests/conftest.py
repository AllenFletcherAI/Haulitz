"""Shared pytest fixtures for the Haulitz test suite.

All fixtures use the canonical schemas from stage2_extract.schemas
and are designed to exercise the four test scenarios:
  1. Clean 2-stop Dry Van (should pass)
  2. Multi-stop Reefer with detention/penalties
  3. Overweight load (should fail weight check)
  4. Revoked carrier (should fail FMCSA, route to quarantine)
"""

from __future__ import annotations

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from haulitz.db.models import Base
from haulitz.stage2_extract.schemas import (
    AccessorialCharge,
    DetentionRules,
    EquipmentType,
    ExtractionResult,
    FieldConfidence,
    PartyInfo,
    PenaltyClause,
    RateConfirmation,
    StopInfo,
    StopType,
    TemperatureRequirements,
)


# ── Database fixtures ─────────────────────────────────────────────────────────


@pytest_asyncio.fixture
async def db_engine():
    """In-memory SQLite async engine with all tables created."""
    _engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield _engine
    await _engine.dispose()


@pytest_asyncio.fixture
async def session(db_engine):
    """Async session scoped to a single test."""
    factory = async_sessionmaker(db_engine, expire_on_commit=False, class_=AsyncSession)
    async with factory() as sess:
        yield sess


# ── Scenario 1: Clean 2-stop Dry Van ─────────────────────────────────────────


@pytest.fixture
def clean_rate_con() -> RateConfirmation:
    return RateConfirmation(
        load_number="LD-2024-78901",
        broker=PartyInfo(
            company_name="ABC Logistics",
            mc_number="MC-654321",
            dot_number="DOT-1234567",
        ),
        carrier=PartyInfo(
            company_name="Swift Haulers",
            mc_number="MC-123456",
            dot_number="DOT-7654321",
        ),
        equipment_type=EquipmentType.DRY_VAN,
        commodity="Electronics - Palletized",
        weight_lbs=38000.0,
        pallet_count=24,
        stops=[
            StopInfo(
                stop_number=1,
                stop_type=StopType.PICKUP,
                facility_name="Acme Distribution Center",
                address="123 Industrial Blvd",
                city="Dallas",
                state="TX",
                zip_code="75201",
                appointment_date="2024-03-15",
                appointment_time_start="08:00",
                appointment_time_end="12:00",
            ),
            StopInfo(
                stop_number=2,
                stop_type=StopType.DELIVERY,
                facility_name="MegaMart DC #47",
                address="456 Commerce Dr",
                city="Atlanta",
                state="GA",
                zip_code="30301",
                appointment_date="2024-03-16",
                appointment_time_start="14:00",
                appointment_time_end="18:00",
            ),
        ],
        line_haul_rate=2850.00,
        fuel_surcharge=342.00,
        accessorials=[
            AccessorialCharge(code="LUMPER", description="Lumper fee", amount=75.00, unit="flat"),
        ],
        total_rate=3267.00,
        payment_terms="Net 30",
    )


# ── Scenario 2: Multi-stop Reefer ────────────────────────────────────────────


@pytest.fixture
def multi_stop_reefer_con() -> RateConfirmation:
    return RateConfirmation(
        load_number="LD-2024-99501",
        broker=PartyInfo(company_name="FrostLine Logistics", mc_number="MC-222222"),
        carrier=PartyInfo(company_name="Arctic Express", mc_number="MC-555555"),
        equipment_type=EquipmentType.REEFER,
        commodity="Frozen Seafood",
        weight_lbs=41000.0,
        temperature=TemperatureRequirements(
            min_temp_f=-10.0,
            max_temp_f=0.0,
            continuous_monitoring=True,
        ),
        stops=[
            StopInfo(
                stop_number=1,
                stop_type=StopType.PICKUP,
                facility_name="Pacific Cold Storage",
                city="Seattle",
                state="WA",
                appointment_date="2024-04-01",
                appointment_time_start="06:00",
                appointment_time_end="08:00",
            ),
            StopInfo(
                stop_number=2,
                stop_type=StopType.DELIVERY,
                facility_name="FreshCo Distribution",
                city="Denver",
                state="CO",
                appointment_date="2024-04-02",
                appointment_time_start="10:00",
                appointment_time_end="14:00",
            ),
            StopInfo(
                stop_number=3,
                stop_type=StopType.DELIVERY,
                facility_name="Mountain Foods DC",
                city="Salt Lake City",
                state="UT",
                appointment_date="2024-04-03",
                appointment_time_start="08:00",
                appointment_time_end="12:00",
            ),
        ],
        line_haul_rate=4200.00,
        fuel_surcharge=504.00,
        accessorials=[
            AccessorialCharge(description="Temp monitoring", amount=150.00, unit="flat"),
            AccessorialCharge(description="Stop-off charge", amount=250.00, unit="flat"),
        ],
        detention=DetentionRules(free_time_minutes=120, rate_per_hour=75.00, max_charge=300.00),
        penalties=[
            PenaltyClause(description="Late delivery", amount=500.00, condition="per stop"),
            PenaltyClause(description="Temp deviation", amount=1000.00, condition="per incident"),
        ],
        total_rate=5104.00,
    )


# ── Scenario 3: Overweight load ──────────────────────────────────────────────


@pytest.fixture
def overweight_rate_con(clean_rate_con) -> RateConfirmation:
    return clean_rate_con.model_copy(update={"weight_lbs": 48500.0}, deep=True)


# ── Scenario 4: Revoked carrier ──────────────────────────────────────────────


@pytest.fixture
def revoked_carrier_con(clean_rate_con) -> RateConfirmation:
    revoked_carrier = PartyInfo(
        company_name="Bad Trucking LLC",
        mc_number="MC-789012",
        dot_number="DOT-9999999",
    )
    return clean_rate_con.model_copy(update={"carrier": revoked_carrier}, deep=True)


# ── Extraction result wrappers ────────────────────────────────────────────────


@pytest.fixture
def clean_extraction_result(clean_rate_con) -> ExtractionResult:
    return ExtractionResult(
        rate_confirmation=clean_rate_con,
        field_confidences=[
            FieldConfidence(field_name="load_number", confidence=0.99),
            FieldConfidence(field_name="broker", confidence=0.97),
            FieldConfidence(field_name="carrier", confidence=0.98),
            FieldConfidence(field_name="stops", confidence=0.95),
            FieldConfidence(field_name="total_rate", confidence=0.96),
        ],
        overall_confidence=0.96,
        model_used="gemini-2.5-flash",
    )


@pytest.fixture
def low_confidence_extraction(clean_rate_con) -> ExtractionResult:
    return ExtractionResult(
        rate_confirmation=clean_rate_con,
        field_confidences=[
            FieldConfidence(field_name="load_number", confidence=0.80),
            FieldConfidence(field_name="broker", confidence=0.75),
        ],
        overall_confidence=0.82,
        model_used="gemini-2.5-flash",
    )


@pytest.fixture
def overweight_extraction(overweight_rate_con) -> ExtractionResult:
    return ExtractionResult(
        rate_confirmation=overweight_rate_con,
        field_confidences=[],
        overall_confidence=0.96,
        model_used="gemini-2.5-flash",
    )


@pytest.fixture
def revoked_carrier_extraction(revoked_carrier_con) -> ExtractionResult:
    return ExtractionResult(
        rate_confirmation=revoked_carrier_con,
        field_confidences=[],
        overall_confidence=0.96,
        model_used="gemini-2.5-flash",
    )
