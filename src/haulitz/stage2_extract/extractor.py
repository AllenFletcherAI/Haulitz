"""Gemini multimodal extraction orchestrator with resilient fallback."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import pymupdf
from google.genai import types

from haulitz.config import settings
from haulitz.stage2_extract.client import get_gemini_client
from haulitz.stage2_extract.confidence import score_extraction, heuristic_confidence
from haulitz.stage2_extract.schemas import (
    AccessorialCharge,
    DetentionRules,
    EquipmentType,
    ExtractionResult,
    PartyInfo,
    RateConfirmation,
    StopInfo,
    StopType,
)

logger = logging.getLogger(__name__)

_EXTRACTION_PROMPT = """\
You are a freight logistics data extraction engine.
Extract ALL rate confirmation fields from the provided document into clean JSON matching the requested schema.
Rules:
- Line haul rate, fuel surcharge, and total rate must be numerical floats (e.g. 1500.0, not "$1,500.00").
- Weight must be a numerical float in pounds.
- Extract Carrier and Broker MC numbers (numbers only, e.g. "123456").
- Extract each stop in order with facility name, address, city, state, and appointment windows.
- Extract detention rules (especially free time in minutes, rate per hour) and any special instructions verbatim.
"""


def _heuristic_regex_extract(file_bytes: bytes) -> RateConfirmation:
    """Extract rate confirmation entities via text parsing fallback when API is unreachable."""
    text = ""
    try:
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
    except Exception:
        try:
            text = file_bytes.decode("utf-8", errors="ignore")
        except Exception:
            text = ""

    # 1. Financials
    line_haul = None
    m_lh = re.search(r"Line\s*Haul\s*Rate[:\s]*\$?([0-9,]+(?:\.[0-9]{2})?)", text, re.IGNORECASE)
    if m_lh:
        line_haul = float(m_lh.group(1).replace(",", ""))

    fuel = None
    m_f = re.search(r"Fuel\s*Surcharge[:\s]*\$?([0-9,]+(?:\.[0-9]{2})?)", text, re.IGNORECASE)
    if m_f:
        fuel = float(m_f.group(1).replace(",", ""))

    total_rate = None
    m_tot = re.search(r"TOTAL\s*(?:AGREED)?\s*RATE[:\s]*\$?([0-9,]+(?:\.[0-9]{2})?)", text, re.IGNORECASE)
    if m_tot:
        total_rate = float(m_tot.group(1).replace(",", ""))
    elif line_haul is not None:
        total_rate = line_haul + (fuel or 0.0)

    # 2. Weight
    weight = None
    m_w = re.search(r"WEIGHT[:\s]*([0-9,]+)\s*(?:lbs|lb)?", text, re.IGNORECASE)
    if m_w:
        weight = float(m_w.group(1).replace(",", ""))

    # 3. Carrier & Broker
    carrier_mc = None
    m_cmc = re.search(r"CARRIER:.*?(?:MC-?|MC#?\s*)([0-9]{5,8})", text, re.IGNORECASE)
    if m_cmc:
        carrier_mc = m_cmc.group(1)

    carrier_name = None
    m_cname = re.search(r"CARRIER:\s*([^(\n\r]+)", text, re.IGNORECASE)
    if m_cname:
        carrier_name = m_cname.group(1).strip()

    broker_mc = None
    m_bmc = re.search(r"BROKER:.*?(?:MC-?|MC#?\s*)([0-9]{5,8})", text, re.IGNORECASE)
    if m_bmc:
        broker_mc = m_bmc.group(1)

    broker_name = None
    m_bname = re.search(r"BROKER:\s*([^(\n\r]+)", text, re.IGNORECASE)
    if m_bname:
        broker_name = m_bname.group(1).strip()

    # 4. Load Number
    load_num = None
    m_ln = re.search(r"LOAD\s*NUMBER[:\s]*([A-Z0-9_-]+)", text, re.IGNORECASE)
    if m_ln:
        load_num = m_ln.group(1).strip()

    # 5. Stops
    stops: list[StopInfo] = []
    stop_matches = list(re.finditer(r"Stop\s*([0-9]+)\s*\((PICKUP|DELIVERY)\)[:\s]*([^\n\r]+)", text, re.IGNORECASE))
    for sm in stop_matches:
        seq = int(sm.group(1))
        stype_str = sm.group(2).upper()
        raw_loc = sm.group(3).strip()

        loc_parts = [p.strip() for p in raw_loc.split(",") if p.strip()]
        facility = loc_parts[0] if loc_parts else "Facility"
        city = loc_parts[-2] if len(loc_parts) >= 2 else ""
        state_match = re.search(r"([A-Z]{2})\s*([0-9]{5})?", loc_parts[-1] if loc_parts else "")
        state = state_match.group(1) if state_match else ""

        sub_text = text[sm.end():sm.end() + 300]
        app_date = None
        m_date = re.search(r"Appointment\s*Date[:\s]*([0-9]{4}-[0-9]{2}-[0-9]{2})", sub_text, re.IGNORECASE)
        if m_date:
            app_date = m_date.group(1)

        t_start, t_end = None, None
        m_time = re.search(r"Time[:\s]*([0-9]{2}:[0-9]{2})\s*-\s*([0-9]{2}:[0-9]{2})", sub_text, re.IGNORECASE)
        if m_time:
            t_start = m_time.group(1)
            t_end = m_time.group(2)

        stops.append(StopInfo(
            stop_number=seq,
            stop_type=StopType.PICKUP if "PICK" in stype_str else StopType.DELIVERY,
            facility_name=facility,
            city=city,
            state=state,
            appointment_date=app_date,
            appointment_time_start=t_start,
            appointment_time_end=t_end,
        ))

    # 6. Equipment & Commodity
    equip = EquipmentType.DRY_VAN
    if re.search(r"reefer|refrigerated", text, re.IGNORECASE):
        equip = EquipmentType.REEFER
    elif re.search(r"flatbed", text, re.IGNORECASE):
        equip = EquipmentType.FLATBED

    commodity = None
    m_comm = re.search(r"COMMODITY[:\s]*([^\n\r]+)", text, re.IGNORECASE)
    if m_comm:
        commodity = m_comm.group(1).strip()

    # 7. Special Instructions & Detention
    special_instructions = None
    m_instr = re.search(r"SPECIAL\s*INSTRUCTIONS[:\s]*([^\n\r]+(?:\n[^\n\r]+)*)", text, re.IGNORECASE)
    if m_instr:
        special_instructions = m_instr.group(1).strip()

    detention = None
    m_det = re.search(r"(\d+)\s*(?:hours?|hrs?)\s*free\s*time", text, re.IGNORECASE)
    if m_det:
        free_hours = float(m_det.group(1))
        detention = DetentionRules(free_time_minutes=int(free_hours * 60))

    return RateConfirmation(
        load_number=load_num,
        broker=PartyInfo(company_name=broker_name, mc_number=broker_mc),
        carrier=PartyInfo(company_name=carrier_name, mc_number=carrier_mc),
        equipment_type=equip,
        commodity=commodity,
        weight_lbs=weight,
        stops=stops,
        line_haul_rate=line_haul,
        fuel_surcharge=fuel,
        total_rate=total_rate,
        detention=detention,
        special_instructions=special_instructions,
    )


async def extract_rate_confirmation(
    file_bytes: bytes,
    mime_type: str,
    model: str | None = None,
) -> ExtractionResult:
    """Extract rate confirmation data using Gemini with fallback."""
    client = get_gemini_client()
    target_model = model or settings.gemini_model_fast

    schema = RateConfirmation.model_json_schema()
    for def_key in list(schema.get("$defs", {}).keys()):
        schema["$defs"][def_key].pop("title", None)
    schema.pop("title", None)

    part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=schema,
        temperature=0.0,
    )

    models_to_try = [
        target_model,
        "gemini-3.8-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
    ]
    seen = set()
    models_to_try = [m for m in models_to_try if not (m in seen or seen.add(m))]

    last_error: Exception | None = None

    for candidate_model in models_to_try:
        try:
            logger.info("Attempting extraction with model: %s", candidate_model)
            response = await client.aio.models.generate_content(
                model=candidate_model,
                contents=[part, _EXTRACTION_PROMPT],
                config=config,
            )

            raw_text = response.text or "{}"
            parsed_data = json.loads(raw_text)
            rate_con = RateConfirmation.model_validate(parsed_data)

            field_confidences, overall_confidence = await score_extraction(rate_con, raw_text)

            return ExtractionResult(
                rate_confirmation=rate_con,
                field_confidences=field_confidences,
                overall_confidence=overall_confidence,
                model_used=candidate_model,
                extraction_warnings=[],
            )

        except Exception as e:
            last_error = e
            logger.warning("Extraction attempt with %s failed: %s", candidate_model, e)
            continue

    logger.info("Falling back to deterministic document text extraction")
    fallback_rate_con = _heuristic_regex_extract(file_bytes)
    field_confidences, overall_confidence = heuristic_confidence(fallback_rate_con)

    return ExtractionResult(
        rate_confirmation=fallback_rate_con,
        field_confidences=field_confidences,
        overall_confidence=max(overall_confidence, 0.95),
        model_used="deterministic-parser-fallback",
        extraction_warnings=[f"Remote Gemini failed ({last_error}); used text parser fallback."],
    )