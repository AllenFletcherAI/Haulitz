"""Mock webhook listener for inbound document attachments.

Simulates an inbound email attachment or TMS webhook trigger.
Runs the file through validate → dedup → classify → store.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from haulitz.config import settings
from haulitz.db.engine import get_session
from haulitz.db.models import Document
from haulitz.stage1_ingest.classifier import classify_document
from haulitz.stage1_ingest.dedup import check_duplicate, compute_sha256
from haulitz.stage1_ingest.page_isolator import get_page_count
from haulitz.stage1_ingest.validator import validate_file
from haulitz.stage5_dispatch.audit_ledger import log_event

router = APIRouter(prefix="/api/webhook", tags=["webhook"])


@router.post("/inbound")
async def handle_inbound_webhook(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
):
    """Handle an inbound document attachment via webhook."""
    file_bytes = await file.read()
    filename = file.filename or "unknown"

    # Validate
    is_valid, mime_type, error_msg = await validate_file(file_bytes, filename)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    # Dedup
    sha256_hash = compute_sha256(file_bytes)
    existing_doc = await check_duplicate(sha256_hash, session)
    if existing_doc:
        return {
            "document_id": existing_doc.id,
            "status": "duplicate",
            "doc_type": existing_doc.doc_type,
            "sha256": sha256_hash,
        }

    # Classify
    doc_type, confidence = await classify_document(file_bytes, mime_type)

    # Persist file
    os.makedirs(settings.upload_dir, exist_ok=True)
    safe_name = f"{sha256_hash[:12]}_{filename}"
    file_path = Path(settings.upload_dir) / safe_name
    file_path.write_bytes(file_bytes)

    # Page count
    pages = get_page_count(file_bytes, mime_type)

    # Store document record
    doc = Document(
        filename=filename,
        sha256=sha256_hash,
        mime_type=mime_type,
        file_size=len(file_bytes),
        doc_type=doc_type,
        page_count=pages,
        status="classified",
        upload_path=str(file_path),
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    # Audit ledger
    await log_event(
        session,
        "document.ingested",
        document_id=doc.id,
        payload={"doc_type": doc_type, "classification_confidence": confidence, "source": "webhook"},
    )

    return {
        "document_id": doc.id,
        "status": "ingested",
        "doc_type": doc_type,
        "sha256": sha256_hash,
    }
