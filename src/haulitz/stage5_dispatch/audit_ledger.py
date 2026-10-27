"""Immutable audit-ledger operations (append-only)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from haulitz.db.models import AuditLedger


async def log_event(
    session: AsyncSession,
    event_type: str,
    document_id: int | None = None,
    extraction_id: int | None = None,
    actor: str = "system",
    payload: dict | None = None,
) -> AuditLedger:
    """Append a new event to the immutable audit ledger."""
    entry = AuditLedger(
        event_type=event_type,
        document_id=document_id,
        extraction_id=extraction_id,
        actor=actor,
        payload=payload,
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return entry


async def get_document_history(session: AsyncSession, document_id: int) -> list[AuditLedger]:
    """Retrieve the full audit history for a document, ordered chronologically."""
    result = await session.execute(
        select(AuditLedger)
        .where(AuditLedger.document_id == document_id)
        .order_by(AuditLedger.created_at.asc())
    )
    return list(result.scalars().all())


async def get_recent_events(session: AsyncSession, limit: int = 50) -> list[AuditLedger]:
    """Retrieve the most recent audit events across all documents."""
    result = await session.execute(
        select(AuditLedger).order_by(AuditLedger.created_at.desc()).limit(limit)
    )
    return list(result.scalars().all())
