from __future__ import annotations

from pydantic import BaseModel

from haulitz.config import settings
from haulitz.stage3_audit.engine import FullAuditResult

class RoutingDecision(BaseModel):
    action: str  # 'auto_dispatch' | 'quarantine'
    reasons: list[str]
    confidence: float
    audit_passed: bool

def route_document(overall_confidence: float, audit_result: FullAuditResult) -> RoutingDecision:
    reasons = []
    
    if overall_confidence < settings.confidence_threshold:
        reasons.append(f"Confidence {overall_confidence} below threshold {settings.confidence_threshold}")
        
    if not audit_result.passed:
        for violation in audit_result.violations:
            reasons.append(f"Audit failure: {violation.check_name} - {violation.message}")
            
    if overall_confidence >= settings.confidence_threshold and audit_result.passed:
        action = 'auto_dispatch'
    else:
        action = 'quarantine'
        
    return RoutingDecision(
        action=action,
        reasons=reasons,
        confidence=overall_confidence,
        audit_passed=audit_result.passed
    )
