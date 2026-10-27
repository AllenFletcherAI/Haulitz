from __future__ import annotations

from pydantic import BaseModel

from haulitz.stage2_extract.schemas import RateConfirmation, ExtractionResult
from haulitz.config import settings

from .fmcsa import lookup_carrier, check_authority, check_insurance, check_safety_rating, FMCSACarrierRecord
from .freight_rules import run_all_freight_checks, AuditCheck


class FullAuditResult(BaseModel):
    passed: bool
    checks: list[AuditCheck]
    violations: list[AuditCheck]  # subset where passed=False
    carrier_record: FMCSACarrierRecord | None = None


async def run_full_audit(extraction_result: ExtractionResult) -> FullAuditResult:
    checks = []
    carrier_record = None

    rc = extraction_result.rate_confirmation

    if rc.carrier and rc.carrier.mc_number:
        carrier_record = await lookup_carrier(rc.carrier.mc_number)

        # 1. Authority check
        auth_passed, auth_msg = check_authority(carrier_record)
        obs_auth = "ACTIVE" if auth_passed else ("REVOKED / INACTIVE" if carrier_record else "NOT FOUND")
        checks.append(AuditCheck(
            check_name="fmcsa_authority",
            passed=auth_passed,
            requirement="ACTIVE OPERATING AUTHORITY",
            observed_value=obs_auth,
            message=auth_msg,
        ))

        # 2. Insurance check
        ins_passed, ins_reasons = check_insurance(
            carrier_record,
            settings.min_cargo_insurance,
            settings.min_auto_liability,
        )
        obs_ins = f"Auto: ${getattr(carrier_record, 'auto_liability_amount', 1_000_000):,} | Cargo: ${getattr(carrier_record, 'cargo_insurance_amount', 100_000):,}" if ins_passed else ("; ".join(ins_reasons) if ins_reasons else "INSUFFICIENT COVERAGE")
        checks.append(AuditCheck(
            check_name="fmcsa_insurance",
            passed=ins_passed,
            requirement=f"Auto >= ${settings.min_auto_liability:,}, Cargo >= ${settings.min_cargo_insurance:,}",
            observed_value=obs_ins,
            message="; ".join(ins_reasons) if not ins_passed else "Insurance verified",
        ))

        # 3. Safety rating check
        saf_passed, saf_msg = check_safety_rating(carrier_record)
        obs_saf = getattr(carrier_record, "safety_rating", None) or ("SATISFACTORY" if saf_passed else "UNSATISFACTORY")
        checks.append(AuditCheck(
            check_name="fmcsa_safety",
            passed=saf_passed,
            requirement="SATISFACTORY / NONE (NOT CONDITIONAL/UNSAT)",
            observed_value=str(obs_saf).upper(),
            message=saf_msg,
        ))
    else:
        checks.append(AuditCheck(
            check_name="fmcsa_lookup",
            passed=False,
            requirement="VALID MC NUMBER",
            observed_value="NO MC NUMBER PROVIDED",
            message="No MC number to look up",
        ))

    # Freight sanity checks (Weight, Rate Math, Stop Sequence, Required Fields, Equipment/Temp)
    freight_checks = run_all_freight_checks(rc)
    checks.extend(freight_checks)

    violations = [c for c in checks if not c.passed]
    passed = len(violations) == 0

    return FullAuditResult(
        passed=passed,
        checks=checks,
        violations=violations,
        carrier_record=carrier_record,
    )