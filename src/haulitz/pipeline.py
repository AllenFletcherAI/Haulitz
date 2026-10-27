"""Pipeline orchestrator — drives a document through all five stages.

Stage 1 (ingest) is handled by the upload/webhook endpoints.
This module runs Stages 2-5 for an already-ingested document.
"""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from haulitz.db.models import (
    AuditResult,
    DispatchRecord,
    Document,
    Extraction,
)
from haulitz.stage2_extract.extractor import extract_rate_confirmation
from haulitz.stage3_audit.engine import run_full_audit
from haulitz.stage4_routing.quarantine import quarantine_document
from haulitz.stage4_routing.router import route_document
from haulitz.stage5_dispatch.audit_ledger import log_event
from haulitz.stage5_dispatch.payload import build_tms_payload
from haulitz.stage5_dispatch.tms_client import dispatch_to_tms

logger = logging.getLogger(__name__)


async def process_document(document_id: int, session: AsyncSession) -> dict:
    """Run the complete pipeline (stages 2-5) for an ingested document.

    Returns a summary dict with status and stage results.
    """

    # ── Load document ─────────────────────────────────────────────────────
    result = await session.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise ValueError(f"Document {document_id} not found")

    with open(doc.upload_path, "rb") as f:
        file_bytes = f.read()

    # ── Stage 2: Extraction ───────────────────────────────────────────────
    try:
        doc.status = "extracting"
        await session.commit()

        extraction_result = await extract_rate_confirmation(file_bytes, doc.mime_type)

        extraction = Extraction(
            document_id=doc.id,
            extracted_data=extraction_result.rate_confirmation.model_dump(mode="json"),
            field_confidences=[fc.model_dump() for fc in extraction_result.field_confidences],
            overall_confidence=extraction_result.overall_confidence,
            model_used=extraction_result.model_used,
        )
        session.add(extraction)
        doc.status = "extracted"
        await session.commit()
        await session.refresh(extraction)

        await log_event(
            session,
            "extraction.completed",
            document_id=doc.id,
            extraction_id=extraction.id,
            payload={"confidence": extraction_result.overall_confidence, "model": extraction_result.model_used},
        )
    except Exception as e:
        logger.exception("Stage 2 failed for document %s", document_id)
        doc.status = "error"
        await session.commit()
        await log_event(session, "extraction.failed", document_id=doc.id, payload={"error": str(e)})
        return {"status": "error", "stage": "extraction", "error": str(e)}

    # ── Stage 3: Audit ────────────────────────────────────────────────────
    try:
        doc.status = "auditing"
        await session.commit()

        audit_res = await run_full_audit(extraction_result)

        db_audit = AuditResult(
            extraction_id=extraction.id,
            checks=[c.model_dump() for c in audit_res.checks],
            passed=audit_res.passed,
            violations=[v.model_dump() for v in audit_res.violations],
        )
        session.add(db_audit)
        doc.status = "audited"
        await session.commit()

        event_type = "audit.passed" if audit_res.passed else "audit.failed"
        await log_event(
            session,
            event_type,
            document_id=doc.id,
            extraction_id=extraction.id,
            payload={"passed": audit_res.passed, "violation_count": len(audit_res.violations)},
        )
    except Exception as e:
        logger.exception("Stage 3 failed for document %s", document_id)
        doc.status = "error"
        await session.commit()
        await log_event(session, "audit.error", document_id=doc.id, payload={"error": str(e)})
        return {"status": "error", "stage": "audit", "error": str(e)}

    # ── Stage 4: Routing ──────────────────────────────────────────────────
    decision = route_document(extraction_result.overall_confidence, audit_res)

    if decision.action == "quarantine":
        reason = "; ".join(decision.reasons) if decision.reasons else "Quarantined by policy"
        violation_codes = [v.check_name for v in audit_res.violations]
        await quarantine_document(session, doc.id, reason, violation_codes)
        doc.status = "quarantined"
        await session.commit()
        await log_event(
            session,
            "document.quarantined",
            document_id=doc.id,
            payload={"reasons": decision.reasons},
        )
        return {
            "status": "quarantined",
            "reasons": decision.reasons,
            "confidence": extraction_result.overall_confidence,
        }

    # ── Stage 5: Dispatch ─────────────────────────────────────────────────
    try:
        doc.status = "dispatching"
        await session.commit()

        tms_payload = build_tms_payload(extraction_result.rate_confirmation)
        tms_response = await dispatch_to_tms(tms_payload)

        dispatch_record = DispatchRecord(
            extraction_id=extraction.id,
            tms_load_id=tms_response.get("load_id"),
            tms_payload=tms_payload.model_dump(mode="json"),
            tms_response=tms_response,
            status="dispatched",
        )
        session.add(dispatch_record)
        doc.status = "dispatched"
        await session.commit()

        await log_event(
            session,
            "dispatch.submitted",
            document_id=doc.id,
            extraction_id=extraction.id,
            payload={"load_id": tms_response.get("load_id")},
        )

        return {
            "status": "dispatched",
            "load_id": tms_response.get("load_id"),
            "confidence": extraction_result.overall_confidence,
        }
    except Exception as e:
        logger.exception("Stage 5 failed for document %s", document_id)
        doc.status = "error"
        await session.commit()
        await log_event(session, "dispatch.failed", document_id=doc.id, payload={"error": str(e)})
        return {"status": "error", "stage": "dispatch", "error": str(e)}
