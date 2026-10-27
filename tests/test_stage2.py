"""Tests for Stage 2 — Extraction schemas & confidence scoring."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from haulitz.stage2_extract.confidence import heuristic_confidence
from haulitz.stage2_extract.schemas import (
    ExtractionResult,
    FieldConfidence,
    RateConfirmation,
)


def test_rate_confirmation_schema_serialization(clean_rate_con):
    """RateConfirmation roundtrips to JSON and back without data loss."""
    json_str = clean_rate_con.model_dump_json()
    parsed = RateConfirmation.model_validate_json(json_str)
    assert parsed.load_number == clean_rate_con.load_number
    assert parsed.total_rate == clean_rate_con.total_rate
    assert len(parsed.stops) == len(clean_rate_con.stops)


def test_extraction_result_defaults():
    """ExtractionResult with empty RateConfirmation has expected defaults."""
    result = ExtractionResult(
        rate_confirmation=RateConfirmation(),
        overall_confidence=0.0,
    )
    assert result.overall_confidence == 0.0
    assert result.field_confidences == []
    assert result.extraction_warnings == []
    assert result.model_used == ""


def test_heuristic_confidence_full_data(clean_rate_con):
    """Fully populated RateConfirmation gets high heuristic confidence."""
    field_confs, overall = heuristic_confidence(clean_rate_con)
    assert overall > 0.85
    assert len(field_confs) > 0


def test_heuristic_confidence_missing_fields():
    """Partially populated data gets proportionally lower confidence."""
    sparse = RateConfirmation(load_number="SPARSE-001")  # most fields missing
    field_confs, overall = heuristic_confidence(sparse)
    assert overall < 0.50


def test_field_confidence_bounds():
    """FieldConfidence validates the 0.0–1.0 range."""
    # Valid
    fc = FieldConfidence(field_name="test", confidence=0.95)
    assert fc.confidence == 0.95

    # Out of range
    with pytest.raises(ValidationError):
        FieldConfidence(field_name="test", confidence=1.5)

    with pytest.raises(ValidationError):
        FieldConfidence(field_name="test", confidence=-0.1)
