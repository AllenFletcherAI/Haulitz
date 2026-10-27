"""Tests for Stage 4 — Exception Routing & Human-in-the-Loop."""

from __future__ import annotations

import pytest

from haulitz.db.models import Document, QuarantineEntry
from haulitz.stage3_audit.engine import FullAuditResult, run_full_audit
from haulitz.stage3_audit.freight_rules import AuditCheck
from haulitz.stage4_routing.quarantine import (
    get_quarantine_entry,
    list_quarantined,
    quarantine_document,
    resolve_quarantine,
)
from haulitz.stage4_routing.router import RoutingDecision, route_document


# ── Routing logic tests ──────────────────────────────────────────────────────


def _make_audit(passed: bool, violations: list[AuditCheck] | None = None) -> FullAuditResult:
    """Helper to build a FullAuditResult for routing tests."""
    return FullAuditResult(
        passed=passed,
        checks=[AuditCheck(check_name="test", passed=passed, message="ok")],
        violations=violations or [],
    )


def test_route_auto_dispatch():
    """High confidence + passed audit → auto_dispatch."""
    audit = _make_audit(passed=True)
    decision = route_document(0.96, audit)
    assert decision.action == "auto_dispatch"
    assert decision.audit_passed is True
    assert decision.reasons == []


def test_route_quarantine_low_confidence():
    """Low confidence → quarantine regardless of audit pass."""
    audit = _make_audit(passed=True)
    decision = route_document(0.82, audit)
    assert decision.action == "quarantine"
    assert any("0.82" in r for r in decision.reasons)


def test_route_quarantine_audit_failed():
    """Failed audit → quarantine even with high confidence."""
    violations = [AuditCheck(check_name="weight_limit", passed=False, message="Overweight")]
    audit = _make_audit(passed=False, violations=violations)
    decision = route_document(0.96, audit)
    assert decision.action == "quarantine"
    assert decision.audit_passed is False


def test_route_quarantine_both():
    """Low confidence AND failed audit → quarantine with multiple reasons."""
    violations = [AuditCheck(check_name="fmcsa_authority", passed=False, message="Revoked")]
    audit = _make_audit(passed=False, violations=violations)
    decision = route_document(0.75, audit)
    assert decision.action == "quarantine"
    assert len(decision.reasons) >= 2  # confidence reason + audit reason


# ── Quarantine DB tests ──────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_quarantine_create(session):
    """Creating a quarantine entry stores it in the DB."""
    # Need a document first
    doc = Document(
        filename="test.pdf",
        sha256="quarantine_test_001",
        mime_type="application/pdf",
        file_size=1024,
        upload_path="/tmp/test.pdf",
        status="audited",
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    entry = await quarantine_document(session, doc.id, "Weight exceeds limit", ["weight_limit"])
    assert entry.id is not None
    assert entry.document_id == doc.id
    assert entry.resolved is False
    assert "Weight" in entry.reason


@pytest.mark.asyncio
async def test_quarantine_resolve(session):
    """Resolving a quarantine entry sets resolved=True and timestamps."""
    doc = Document(
        filename="test2.pdf",
        sha256="quarantine_test_002",
        mime_type="application/pdf",
        file_size=512,
        upload_path="/tmp/test2.pdf",
        status="quarantined",
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    entry = await quarantine_document(session, doc.id, "Low confidence")
    resolved = await resolve_quarantine(session, entry.id, "Manually verified", "john_operator")
    assert resolved.resolved is True
    assert resolved.resolved_by == "john_operator"
    assert resolved.operator_notes == "Manually verified"
    assert resolved.resolved_at is not None


@pytest.mark.asyncio
async def test_quarantine_list_active(session):
    """list_quarantined returns only unresolved entries by default."""
    doc = Document(
        filename="test3.pdf",
        sha256="quarantine_test_003",
        mime_type="application/pdf",
        file_size=256,
        upload_path="/tmp/test3.pdf",
        status="quarantined",
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    # Create 2 entries, resolve 1
    e1 = await quarantine_document(session, doc.id, "Issue A")
    e2 = await quarantine_document(session, doc.id, "Issue B")
    await resolve_quarantine(session, e1.id, "Fixed")

    active = await list_quarantined(session, include_resolved=False)
    assert len(active) == 1
    assert active[0].id == e2.id
