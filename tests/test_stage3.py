"""Tests for Stage 3 — Policy, Compliance & Sanity Audit."""

from __future__ import annotations

import pytest

from haulitz.stage3_audit.engine import run_full_audit
from haulitz.stage3_audit.fmcsa import (
    FMCSACarrierRecord,
    check_authority,
    check_insurance,
    check_safety_rating,
    lookup_carrier,
)
from haulitz.stage3_audit.freight_rules import (
    check_equipment_temp,
    check_rate_math,
    check_required_fields,
    check_stop_sequence,
    check_weight,
    run_all_freight_checks,
)
from haulitz.stage2_extract.schemas import RateConfirmation, EquipmentType


# ── Weight checks ─────────────────────────────────────────────────────────────


def test_weight_check_pass(clean_rate_con):
    result = check_weight(clean_rate_con)
    assert result.passed is True


def test_weight_check_fail(overweight_rate_con):
    result = check_weight(overweight_rate_con)
    assert result.passed is False
    assert "48,500" in result.message


# ── Rate math checks ─────────────────────────────────────────────────────────


def test_rate_math_check_pass(clean_rate_con):
    result = check_rate_math(clean_rate_con)
    assert result.passed is True


def test_rate_math_check_fail(clean_rate_con):
    bad = clean_rate_con.model_copy(update={"total_rate": 99999.00}, deep=True)
    result = check_rate_math(bad)
    assert result.passed is False
    assert "mismatch" in result.message.lower()


# ── Stop sequence checks ─────────────────────────────────────────────────────


def test_stop_sequence_valid(clean_rate_con):
    result = check_stop_sequence(clean_rate_con)
    assert result.passed is True


def test_stop_sequence_invalid(clean_rate_con):
    """Swap dates so stop 2 is before stop 1."""
    bad = clean_rate_con.model_copy(deep=True)
    bad.stops[1].appointment_date = "2024-03-14"  # before stop 1's 2024-03-15
    result = check_stop_sequence(bad)
    assert result.passed is False
    assert "chronological" in result.message.lower() or "Non-chronological" in result.message


# ── Required fields checks ───────────────────────────────────────────────────


def test_required_fields_present(clean_rate_con):
    result = check_required_fields(clean_rate_con)
    assert result.passed is True


def test_required_fields_missing():
    empty = RateConfirmation()
    result = check_required_fields(empty)
    assert result.passed is False
    assert "load_number" in result.message


# ── Equipment temp checks ────────────────────────────────────────────────────


def test_reefer_temp_required_pass(multi_stop_reefer_con):
    """Reefer with temperature requirements passes."""
    result = check_equipment_temp(multi_stop_reefer_con)
    assert result.passed is True


def test_reefer_temp_required_fail():
    """Reefer without temperature requirements fails."""
    reefer_no_temp = RateConfirmation(
        equipment_type=EquipmentType.REEFER,
        temperature=None,
    )
    result = check_equipment_temp(reefer_no_temp)
    assert result.passed is False


# ── FMCSA mock lookups ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_fmcsa_mock_active_carrier():
    record = await lookup_carrier("MC-123456")
    assert record.authority_status == "active"
    assert record.cargo_insurance == 100000.0


@pytest.mark.asyncio
async def test_fmcsa_mock_revoked_carrier():
    record = await lookup_carrier("MC-789012")
    assert record.authority_status == "revoked"
    assert record.out_of_service is True


def test_fmcsa_authority_check_pass():
    rec = FMCSACarrierRecord(mc_number="MC-123456", authority_status="active")
    passed, msg = check_authority(rec)
    assert passed is True


def test_fmcsa_authority_check_fail():
    rec = FMCSACarrierRecord(mc_number="MC-789012", authority_status="revoked")
    passed, msg = check_authority(rec)
    assert passed is False


def test_fmcsa_insurance_check_pass():
    rec = FMCSACarrierRecord(mc_number="X", cargo_insurance=250000, auto_liability=1500000)
    passed, reasons = check_insurance(rec, 100000, 1000000)
    assert passed is True
    assert reasons == []


def test_fmcsa_insurance_check_fail():
    rec = FMCSACarrierRecord(mc_number="X", cargo_insurance=50000, auto_liability=500000)
    passed, reasons = check_insurance(rec, 100000, 1000000)
    assert passed is False
    assert len(reasons) == 2


# ── Full audit integration ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_full_audit_clean_pass(clean_extraction_result):
    result = await run_full_audit(clean_extraction_result)
    assert result.passed is True
    assert len(result.violations) == 0


@pytest.mark.asyncio
async def test_full_audit_overweight_fail(overweight_extraction):
    result = await run_full_audit(overweight_extraction)
    assert result.passed is False
    weight_violations = [v for v in result.violations if v.check_name == "weight_limit"]
    assert len(weight_violations) == 1


@pytest.mark.asyncio
async def test_full_audit_revoked_carrier(revoked_carrier_extraction):
    result = await run_full_audit(revoked_carrier_extraction)
    assert result.passed is False
    auth_violations = [v for v in result.violations if v.check_name == "fmcsa_authority"]
    assert len(auth_violations) == 1
