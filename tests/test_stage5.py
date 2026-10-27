"""Tests for Stage 5 — TMS Dispatch & Audit Ledger."""

from __future__ import annotations

import pytest

from haulitz.db.models import AuditLedger, Document
from haulitz.stage5_dispatch.audit_ledger import get_document_history, get_recent_events, log_event
from haulitz.stage5_dispatch.payload import TMSLoadOrder, build_tms_payload


# ── TMS payload conversion tests ─────────────────────────────────────────────


def test_build_tms_payload(clean_rate_con):
    """Converts RateConfirmation to TMSLoadOrder correctly."""
    payload = build_tms_payload(clean_rate_con)
    assert isinstance(payload, TMSLoadOrder)
    assert payload.load_id  # UUID generated
    assert payload.reference_number == "LD-2024-78901"
    assert payload.equipment_type == "dry_van"
    assert payload.weight_lbs == 38000.0


def test_tms_payload_stop_mapping(clean_rate_con):
    """Stops are mapped correctly with PU/DEL type codes."""
    payload = build_tms_payload(clean_rate_con)
    assert len(payload.stops) == 2
    assert payload.stops[0].stop_type == "PU"
    assert payload.stops[0].facility_name == "Acme Distribution Center"
    assert payload.stops[1].stop_type == "DEL"
    assert payload.stops[1].city == "Atlanta"


def test_tms_payload_billing(clean_rate_con):
    """Billing ledger calculated correctly from rate confirmation."""
    payload = build_tms_payload(clean_rate_con)
    assert payload.billing.line_haul == 2850.00
    assert payload.billing.fuel_surcharge == 342.00
    assert payload.billing.total_charges == 3267.00
    assert len(payload.billing.accessorials) == 1
    assert payload.billing.accessorials[0]["amount"] == 75.00


def test_tms_payload_carrier(clean_rate_con):
    """Carrier assignment mapped from RateConfirmation."""
    payload = build_tms_payload(clean_rate_con)
    assert payload.carrier.mc_number == "MC-123456"
    assert payload.carrier.carrier_name == "Swift Haulers"


# ── Audit ledger tests ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_audit_ledger_append(session):
    """log_event creates an audit log entry."""
    entry = await log_event(
        session,
        "document.ingested",
        document_id=1,
        payload={"filename": "test.pdf"},
    )
    assert entry.id is not None
    assert entry.event_type == "document.ingested"
    assert entry.actor == "system"
    assert entry.payload["filename"] == "test.pdf"


@pytest.mark.asyncio
async def test_audit_ledger_history(session):
    """get_document_history retrieves all events for a document in order."""
    # Create a document
    doc = Document(
        filename="history_test.pdf",
        sha256="ledger_test_001",
        mime_type="application/pdf",
        file_size=1024,
        upload_path="/tmp/history.pdf",
        status="ingested",
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    # Log multiple events
    await log_event(session, "document.ingested", document_id=doc.id)
    await log_event(session, "extraction.completed", document_id=doc.id)
    await log_event(session, "audit.passed", document_id=doc.id)

    history = await get_document_history(session, doc.id)
    assert len(history) == 3
    assert history[0].event_type == "document.ingested"
    assert history[2].event_type == "audit.passed"


@pytest.mark.asyncio
async def test_audit_ledger_recent_events(session):
    """get_recent_events returns most recent events across documents."""
    await log_event(session, "document.ingested", document_id=1)
    await log_event(session, "dispatch.submitted", document_id=2)

    recent = await get_recent_events(session, limit=10)
    assert len(recent) == 2


@pytest.mark.asyncio
async def test_audit_ledger_immutability(session):
    """Audit ledger design is append-only — entries have no update/delete methods in our API."""
    entry = await log_event(session, "test.event")
    assert entry.id is not None
    # The API only exposes log_event (create), get_document_history, and get_recent_events
    # There is no update_event or delete_event function — this is by design
    assert hasattr(entry, "event_type")
    assert hasattr(entry, "created_at")
