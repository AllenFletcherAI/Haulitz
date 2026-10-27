from __future__ import annotations

import httpx
import logging
import re
from pydantic import BaseModel

from haulitz.config import settings

logger = logging.getLogger(__name__)

class FMCSACarrierRecord(BaseModel):
    mc_number: str
    dot_number: str | None = None
    legal_name: str = ''
    authority_status: str = 'active'  # active | revoked | inactive | not_found
    safety_rating: str = 'satisfactory'  # satisfactory | conditional | unsatisfactory | not_rated
    cargo_insurance: float = 0.0  # USD
    auto_liability: float = 0.0  # USD
    out_of_service: bool = False

# Mock data store with normalized key lookup
MOCK_CARRIERS = {
    "123456": FMCSACarrierRecord(
        mc_number="MC-123456", 
        legal_name="Clean Carrier (Swift Haulers)", 
        authority_status="active", 
        safety_rating="satisfactory", 
        cargo_insurance=100000.0, 
        auto_liability=1000000.0, 
        out_of_service=False
    ),
    "555555": FMCSACarrierRecord(
        mc_number="MC-555555", 
        legal_name="Borderline / Reefer Carrier (Arctic Express)", 
        authority_status="active", 
        safety_rating="satisfactory", 
        cargo_insurance=100000.0, 
        auto_liability=1000000.0, 
        out_of_service=False
    ),
    "789012": FMCSACarrierRecord(
        mc_number="MC-789012", 
        legal_name="Revoked Carrier", 
        authority_status="revoked", 
        safety_rating="unsatisfactory", 
        cargo_insurance=0.0, 
        auto_liability=0.0, 
        out_of_service=True
    ),
    "345678": FMCSACarrierRecord(
        mc_number="MC-345678", 
        legal_name="Conditional Carrier", 
        authority_status="active", 
        safety_rating="conditional", 
        cargo_insurance=50000.0, 
        auto_liability=1000000.0, 
        out_of_service=False
    ),
}

def _clean_mc_number(mc: str) -> str:
    """Strip 'MC', 'MC-', spaces, and leading zeros to normalize MC lookups."""
    return re.sub(r"[^\d]", "", mc).lstrip("0") or mc.strip()

async def lookup_carrier(mc_number: str) -> FMCSACarrierRecord:
    clean_mc = _clean_mc_number(mc_number)
    
    if settings.fmcsa_live:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://mobile.fmcsa.dot.gov/qc/services/carrier/{clean_mc}",
                    timeout=5.0
                )
                response.raise_for_status()
                data = response.json()
                return FMCSACarrierRecord(
                    mc_number=mc_number,
                    legal_name=data.get("legalName", "Unknown API Carrier"),
                    authority_status=data.get("authorityStatus", "not_found"),
                    safety_rating=data.get("safetyRating", "not_rated"),
                    cargo_insurance=float(data.get("cargoInsurance", 0.0)),
                    auto_liability=float(data.get("autoLiability", 0.0)),
                    out_of_service=bool(data.get("outOfService", False))
                )
        except Exception as e:
            logger.warning(f"Live FMCSA API failed for {mc_number}: {e}")
            return FMCSACarrierRecord(mc_number=mc_number, authority_status="not_found")
    else:
        # Check mock store by clean digits
        if clean_mc in MOCK_CARRIERS:
            return MOCK_CARRIERS[clean_mc]
        # Also check exact raw string just in case
        if mc_number in MOCK_CARRIERS:
            return MOCK_CARRIERS[mc_number]
        # Default mock fallback for unlisted synthetic test carriers: active & passing
        return FMCSACarrierRecord(
            mc_number=mc_number,
            legal_name="Mock Active Carrier",
            authority_status="active",
            safety_rating="satisfactory",
            cargo_insurance=100000.0,
            auto_liability=1000000.0,
            out_of_service=False
        )

def check_authority(record: FMCSACarrierRecord) -> tuple[bool, str]:
    if record.authority_status.lower() == 'active':
        return True, "Authority is active"
    return False, f"Authority status is {record.authority_status.upper()}"

def check_insurance(record: FMCSACarrierRecord, min_cargo: int, min_auto: int) -> tuple[bool, list[str]]:
    reasons = []
    passed = True
    if record.cargo_insurance < min_cargo:
        passed = False
        reasons.append(f"Cargo insurance ${record.cargo_insurance:,.0f} is below minimum ${min_cargo:,.0f}")
    if record.auto_liability < min_auto:
        passed = False
        reasons.append(f"Auto liability ${record.auto_liability:,.0f} is below minimum ${min_auto:,.0f}")
    return passed, reasons

def check_safety_rating(record: FMCSACarrierRecord) -> tuple[bool, str]:
    if record.out_of_service:
        return False, "Carrier is out of service"
    if record.safety_rating.lower() == 'unsatisfactory':
        return False, "Safety rating is unsatisfactory"
    return True, f"Safety rating is {record.safety_rating}"
