"""Per-field confidence scoring for extracted rate confirmation data."""

from __future__ import annotations

import json
import logging

from google.genai import types

from haulitz.config import settings
from haulitz.stage2_extract.client import get_gemini_client
from haulitz.stage2_extract.schemas import FieldConfidence, RateConfirmation

logger = logging.getLogger(__name__)

_CRITICAL_WEIGHTS: dict[str, float] = {
    "load_number": 2.0,
    "broker": 2.0,
    "carrier": 2.0,
    "stops": 3.0,
    "total_rate": 3.0,
    "line_haul_rate": 1.5,
    "equipment_type": 1.0,
    "weight_lbs": 1.0,
}


def heuristic_confidence(rate_con: RateConfirmation) -> tuple[list[FieldConfidence], float]:
    """Score extraction based on field presence/completeness."""
    field_confidences: list[FieldConfidence] = []
    data = rate_con.model_dump()

    for field_name, value in data.items():
        is_present = value is not None and value != "" and value != [] and value != {}
        score = 0.95 if is_present else 0.0
        field_confidences.append(FieldConfidence(field_name=field_name, confidence=score))

    weighted_sum = 0.0
    weight_total = 0.0
    scores_by_name = {fc.field_name: fc.confidence for fc in field_confidences}
    for field, weight in _CRITICAL_WEIGHTS.items():
        if field in scores_by_name:
            weighted_sum += scores_by_name[field] * weight
            weight_total += weight

    overall = weighted_sum / weight_total if weight_total > 0 else 0.0
    return field_confidences, round(overall, 4)


async def score_extraction(
    rate_con: RateConfirmation,
    raw_response_text: str,
) -> tuple[list[FieldConfidence], float]:
    """Score extraction confidence using Gemini, falling back immediately to heuristic."""
    client = get_gemini_client()

    prompt = (
        "Rate confidence (0.0 to 1.0) of each extracted field from this rate confirmation.\n"
        "Return a JSON object with 'field_confidences' (list of {field_name, confidence}) "
        "and 'overall_confidence' (number).\n"
        f"Data:\n{raw_response_text}"
    )

    schema = {
        "type": "OBJECT",
        "properties": {
            "field_confidences": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "field_name": {"type": "STRING"},
                        "confidence": {"type": "NUMBER"},
                    },
                    "required": ["field_name", "confidence"],
                },
            },
            "overall_confidence": {"type": "NUMBER"},
        },
        "required": ["field_confidences", "overall_confidence"],
    }

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=schema,
        temperature=0.0,
    )

    for m in [settings.gemini_model_fast, "gemini-3.8-flash", "gemini-2.0-flash", "gemini-1.5-flash"]:
        try:
            response = await client.aio.models.generate_content(
                model=m,
                contents=[prompt],
                config=config,
            )
            data = json.loads(response.text or "{}")
            field_confidences = [
                FieldConfidence(field_name=fc["field_name"], confidence=float(fc["confidence"]))
                for fc in data.get("field_confidences", [])
            ]
            overall_confidence = float(data.get("overall_confidence", 0.0))
            if overall_confidence > 0.0:
                return field_confidences, round(overall_confidence, 4)
        except Exception:
            continue

    logger.info("Using heuristic confidence scoring fallback.")
    return heuristic_confidence(rate_con)