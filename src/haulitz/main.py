"""Haulitz FastAPI application - all API routes and static file serving."""

from __future__ import annotations

import logging
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from haulitz.config import settings
from haulitz.db.engine import get_session, init_db
from haulitz.db.models import (
    AuditLedger,
    AuditResult,
    DispatchRecord,
    Document,
    Extraction,
    QuarantineEntry,
)
from haulitz.pipeline import process_document
from haulitz.stage1_ingest.classifier import classify_document
from haulitz.stage1_ingest.dedup import check_duplicate, compute_sha256
from haulitz.stage1_ingest.page_isolator import get_page_count, render_page
from haulitz.stage1_ingest.validator import validate_file
from haulitz.stage1_ingest.webhook import router as webhook_router
from haulitz.stage4_routing.quarantine import list_quarantined, resolve_quarantine
from haulitz.stage5_dispatch.audit_ledger import get_document_history, get_recent_events
from haulitz.stage5_dispatch.tms_mock_server import router as tms_router

logger = logging.getLogger(__name__)

MONTH_NAMES = [
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def _get_ordinal_suffix(day: int) -> str:
    """Return ordinal suffix for a calendar day."""
    if 11 <= (day % 100) <= 13:
        return "th"
    last_digit = day % 10
    if last_digit == 1:
        return "st"
    if last_digit == 2:
        return "nd"
    if last_digit == 3:
        return "rd"
    return "th"


def _format_appointment_window(date_str: str, time_window: str) -> tuple[str, str]:
    """Format appointment window into MM/DD/YYYY HH:MM-HH:MM and written Month Day, Year tooltip."""
    clean_date = (date_str or "").strip()
    clean_time = (time_window or "").strip()

    mdy_date = clean_date
    verbal_date = clean_date

    m_iso = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$", clean_date)
    if m_iso:
        year_val = int(m_iso.group(1))
        month_val = int(m_iso.group(2))
        day_val = int(m_iso.group(3))
        mdy_date = f"{month_val:02d}/{day_val:02d}/{year_val:04d}"
        if 1 <= month_val <= 12:
            m_name = MONTH_NAMES[month_val]
            suffix = _get_ordinal_suffix(day_val)
            verbal_date = f"{m_name} {day_val}{suffix}, {year_val}"

    display_str = f"{mdy_date} {clean_time}".strip() if (mdy_date or clean_time) else "FCFS"
    tooltip_str = verbal_date

    return display_str, tooltip_str


def _resolve_file_path(stored_path: str, filename: str | None = None) -> Path | None:
    """Resolve an upload file path robustly against current working directory."""
    if not stored_path:
        return None
    p = Path(stored_path)
    if p.is_file():
        return p.resolve()
    upload_dir = Path(settings.upload_dir).resolve()
    candidate = upload_dir / p.name
    if candidate.is_file():
        return candidate.resolve()
    if filename:
        for f in upload_dir.glob(f"*{filename}*"):
            if f.is_file():
                return f.resolve()
    return None


# -- Lifespan ------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: initialise DB and ensure upload directory exists."""
    upload_dir = Path(settings.upload_dir).resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)
    await init_db()
    logger.info("Haulitz started - DB initialised, upload dir: %s", upload_dir)
    yield


# -- App -----------------------------------------------------------------------

app = FastAPI(
    title="Haulitz",
    description="Autonomous freight rate confirmation pipeline",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(webhook_router)
app.include_router(tms_router)


# -- Document endpoints --------------------------------------------------------


@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
):
    """Upload a document - runs Stage 1 (validate -> dedup -> classify -> store)."""
    file_bytes = await file.read()
    filename = file.filename or "unknown"

    is_valid, mime_type, error_msg = await validate_file(file_bytes, filename)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    sha256 = compute_sha256(file_bytes)
    existing = await check_duplicate(sha256, session)
    if existing:
        return {
            "id": existing.id,
            "filename": existing.filename,
            "status": existing.status,
            "page_count": existing.page_count,
            "sha256": sha256,
        }

    doc_type, _cls_confidence = await classify_document(file_bytes, mime_type)

    upload_dir = Path(settings.upload_dir).resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{sha256[:12]}_{filename}"
    file_path = upload_dir / safe_name
    file_path.write_bytes(file_bytes)

    pages = get_page_count(file_bytes, mime_type)

    doc = Document(
        filename=filename,
        sha256=sha256,
        mime_type=mime_type,
        file_size=len(file_bytes),
        doc_type=doc_type,
        page_count=pages,
        status="classified",
        upload_path=str(file_path.resolve()),
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    return {
        "id": doc.id,
        "filename": doc.filename,
        "doc_type": doc.doc_type,
        "page_count": doc.page_count,
        "status": doc.status,
        "sha256": sha256,
    }


@app.get("/api/documents")
async def list_documents(session: AsyncSession = Depends(get_session)):
    """List all documents, newest first, including confidence and active quarantine info."""
    result = await session.execute(select(Document).order_by(Document.created_at.desc()))
    docs = result.scalars().all()

    out = []
    for d in docs:
        ext_res = await session.execute(
            select(Extraction.overall_confidence)
            .where(Extraction.document_id == d.id)
            .order_by(Extraction.created_at.desc())
            .limit(1)
        )
        conf = ext_res.scalars().first()

        q_res = await session.execute(
            select(QuarantineEntry.reason)
            .where(QuarantineEntry.document_id == d.id, QuarantineEntry.resolved == False)
            .order_by(QuarantineEntry.created_at.desc())
            .limit(1)
        )
        q_reason = q_res.scalars().first()

        out.append({
            "id": d.id,
            "filename": d.filename,
            "doc_type": d.doc_type,
            "status": d.status,
            "page_count": d.page_count,
            "file_size": d.file_size,
            "confidence_score": conf,
            "flag_reason": q_reason or ("POLICY_VIOLATION" if (d.status or "").lower() == "quarantined" else None),
            "created_at": d.created_at.isoformat() if d.created_at else None,
        })
    return out


@app.get("/api/documents/{doc_id}")
async def get_document(doc_id: int, session: AsyncSession = Depends(get_session)):
    """Get full document details with normalized structure matching the canonical schemas."""
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    ext_result = await session.execute(
        select(Extraction)
        .where(Extraction.document_id == doc_id)
        .order_by(Extraction.created_at.desc())
        .limit(1)
    )
    extraction = ext_result.scalars().first()

    audit = None
    dispatch_record = None
    if extraction:
        audit_result = await session.execute(
            select(AuditResult)
            .where(AuditResult.extraction_id == extraction.id)
            .order_by(AuditResult.created_at.desc())
            .limit(1)
        )
        audit = audit_result.scalars().first()

        disp_res = await session.execute(
            select(DispatchRecord)
            .where(DispatchRecord.extraction_id == extraction.id)
            .order_by(DispatchRecord.created_at.desc())
            .limit(1)
        )
        dispatch_record = disp_res.scalars().first()

    extracted_dict = {}
    if extraction and extraction.extracted_data:
        extracted_dict = extraction.extracted_data

    # Map stops according to StopInfo schema with MM/DD/YYYY formatting and Month Day, Year tooltip
    raw_stops = extracted_dict.get("stops", [])
    normalized_stops = []
    for s in raw_stops:
        if isinstance(s, dict):
            t_start = (s.get("appointment_time_start") or "").strip()
            t_end = (s.get("appointment_time_end") or "").strip()
            time_window = f"{t_start} - {t_end}".strip(" -") if (t_start or t_end) else ""
            raw_date = (s.get("appointment_date") or "").strip()

            display_window, verbal_tooltip = _format_appointment_window(raw_date, time_window)

            normalized_stops.append({
                "stop_number": s.get("stop_number", 1),
                "stop_type": (s.get("stop_type") or "STOP").upper(),
                "facility_name": s.get("facility_name") or s.get("address") or "N/A",
                "city": s.get("city") or "",
                "state": s.get("state") or "",
                "appointment_date_raw": raw_date,
                "appointment_window": display_window,
                "appointment_tooltip": verbal_tooltip,
            })

    carrier_obj = extracted_dict.get("carrier") or {}
    carrier_mc = carrier_obj.get("mc_number") if isinstance(carrier_obj, dict) else extracted_dict.get("carrier_mc")

    special_terms = {
        "accessorials": extracted_dict.get("accessorials", []),
        "detention": extracted_dict.get("detention"),
        "penalties": extracted_dict.get("penalties", []),
        "temperature": extracted_dict.get("temperature"),
        "special_instructions": extracted_dict.get("special_instructions"),
    }

    audit_checks = []
    if audit and audit.checks:
        if isinstance(audit.checks, list):
            for c in audit.checks:
                if isinstance(c, dict):
                    audit_checks.append({
                        "rule_name": str(c.get("check_name") or c.get("check") or "AUDIT_CHECK").replace("_", " ").upper(),
                        "requirement": str(c.get("requirement") or "PASS"),
                        "observed_value": str(c.get("observed_value") or c.get("observed") or c.get("detail") or "N/A"),
                        "passed": bool(c.get("passed", True)),
                    })
        elif isinstance(audit.checks, dict):
            for k, v in audit.checks.items():
                audit_checks.append({
                    "rule_name": k.replace("_", " ").upper(),
                    "requirement": str(v.get("requirement", "PASS") if isinstance(v, dict) else "PASS"),
                    "observed_value": str(v.get("observed_value") or v.get("observed", v) if isinstance(v, dict) else v),
                    "passed": bool(v.get("passed", True) if isinstance(v, dict) else bool(v)),
                })

    tms_payload = None
    if dispatch_record and dispatch_record.tms_payload:
        tms_payload = dispatch_record.tms_payload
    elif extracted_dict:
        tms_payload = extracted_dict

    return {
        "id": doc.id,
        "filename": doc.filename,
        "status": doc.status,
        "doc_type": doc.doc_type,
        "page_count": doc.page_count or 1,
        "confidence_score": extraction.overall_confidence if extraction else None,
        "extraction": {
            "line_haul_rate": extracted_dict.get("line_haul_rate") or extracted_dict.get("total_rate"),
            "total_weight": extracted_dict.get("weight_lbs") or extracted_dict.get("total_weight"),
            "carrier_mc": carrier_mc,
            "commodity": extracted_dict.get("commodity"),
            "equipment_type": extracted_dict.get("equipment_type"),
            "stops": normalized_stops,
            "special_terms": special_terms,
        } if extraction else None,
        "audit_results": audit_checks,
        "tms_payload": tms_payload,
    }


@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: int, session: AsyncSession = Depends(get_session)):
    """Delete document and all dependent database rows cleanly."""
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        ext_res = await session.execute(
            select(Extraction.id).where(Extraction.document_id == doc_id)
        )
        ext_ids = ext_res.scalars().all()

        if ext_ids:
            await session.execute(
                delete(DispatchRecord).where(DispatchRecord.extraction_id.in_(ext_ids))
            )

        await session.execute(
            delete(AuditLedger).where(AuditLedger.document_id == doc_id)
        )

        resolved_file = _resolve_file_path(doc.upload_path, doc.filename)
        if resolved_file and resolved_file.is_file():
            try:
                resolved_file.unlink()
            except OSError:
                pass

        await session.delete(doc)
        await session.commit()

        return {"status": "deleted", "id": doc_id}

    except Exception as e:
        logger.exception("Error during document deletion for doc_id=%s", doc_id)
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Database deletion error: {str(e)}")


@app.get("/api/documents/{doc_id}/pages/{page_num}")
async def get_document_page(
    doc_id: int,
    page_num: int,
    session: AsyncSession = Depends(get_session),
):
    """Render a document page as PNG."""
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    resolved_path = _resolve_file_path(doc.upload_path, doc.filename)
    if not resolved_path:
        raise HTTPException(status_code=404, detail=f"File not found on disk: {doc.upload_path}")

    file_bytes = resolved_path.read_bytes()

    try:
        png_bytes = render_page(file_bytes, doc.mime_type, page_num)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return Response(content=png_bytes, media_type="image/png")


# -- Pipeline endpoints --------------------------------------------------------


@app.post("/api/documents/{doc_id}/process")
async def process_doc(doc_id: int, session: AsyncSession = Depends(get_session)):
    """Ensure upload path is absolute, then trigger the full pipeline (stages 2-5)."""
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    resolved_path = _resolve_file_path(doc.upload_path, doc.filename)
    if not resolved_path:
        raise HTTPException(status_code=404, detail=f"File not found on disk at {doc.upload_path}")

    if str(resolved_path) != doc.upload_path:
        doc.upload_path = str(resolved_path)
        session.add(doc)
        await session.commit()

    try:
        result = await process_document(doc_id, session)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.exception("Pipeline failed unexpectedly for doc_id=%s", doc_id)
        raise HTTPException(status_code=500, detail=f"Pipeline error: {e}")


@app.get("/api/documents/{doc_id}/status")
async def get_doc_status(doc_id: int, session: AsyncSession = Depends(get_session)):
    """Get the current pipeline status of a document."""
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"id": doc.id, "status": doc.status}


# -- Quarantine endpoints ------------------------------------------------------


@app.get("/api/quarantine")
async def get_quarantined(session: AsyncSession = Depends(get_session)):
    """List all active quarantine entries."""
    entries = await list_quarantined(session)
    return [
        {
            "id": e.id,
            "document_id": e.document_id,
            "reason": e.reason,
            "violation_codes": e.violation_codes,
            "resolved": e.resolved,
            "operator_notes": e.operator_notes,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in entries
    ]


@app.post("/api/quarantine/{doc_or_q_id}/override")
@app.post("/api/quarantine/{doc_or_q_id}/resolve")
async def resolve_quarantine_entry(
    doc_or_q_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Override quarantine by either document ID or quarantine entry ID."""
    entry = await session.get(QuarantineEntry, doc_or_q_id)
    if not entry:
        res = await session.execute(
            select(QuarantineEntry).where(
                QuarantineEntry.document_id == doc_or_q_id,
                QuarantineEntry.resolved == False
            ).limit(1)
        )
        entry = res.scalars().first()

    if entry:
        await resolve_quarantine(
            session=session,
            quarantine_id=entry.id,
            operator_notes="Manual override from terminal UI",
            resolved_by="terminal_operator"
        )
        doc = await session.get(Document, entry.document_id)
        if doc:
            doc.status = "ready_for_dispatch"
            session.add(doc)
            await session.commit()
        return {"status": "resolved", "document_id": entry.document_id}

    doc = await session.get(Document, doc_or_q_id)
    if doc:
        doc.status = "ready_for_dispatch"
        session.add(doc)
        await session.commit()
        return {"status": "resolved", "document_id": doc.id}

    raise HTTPException(status_code=404, detail="Quarantine record not found")


# -- Dashboard endpoints ------------------------------------------------------


@app.get("/api/dashboard/stats")
async def get_stats(session: AsyncSession = Depends(get_session)):
    """Aggregate pipeline statistics."""
    total = (await session.execute(select(func.count(Document.id)))).scalar() or 0
    by_status = {}
    for status_val in ["classified", "extracted", "audited", "dispatched", "quarantined", "error"]:
        count = (
            await session.execute(
                select(func.count(Document.id)).where(Document.status == status_val)
            )
        ).scalar() or 0
        by_status[status_val] = count

    return {
        "total_documents": total,
        "by_status": by_status,
    }


# -- Audit history endpoint ---------------------------------------------------


@app.get("/api/documents/{doc_id}/history")
async def doc_history(doc_id: int, session: AsyncSession = Depends(get_session)):
    """Return the immutable audit ledger history for a document."""
    events = await get_document_history(session, doc_id)
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "actor": e.actor,
            "payload": e.payload,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in events
    ]


# -- Static files & SPA fallback ----------------------------------------------

_static_dir = Path(__file__).parent / "static"
_static_dir.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(_static_dir)), name="static")


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """Serve the single-page application for any non-API path."""
    index = _static_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return HTMLResponse("<h1>Haulitz - UI not found. Ensure static/index.html exists.</h1>")


# -- CLI entry point ----------------------------------------------------------


def cli():
    """Launch the Haulitz server via Uvicorn."""
    import uvicorn

    uvicorn.run("haulitz.main:app", host=settings.host, port=settings.port, reload=True)


if __name__ == "__main__":
    cli()