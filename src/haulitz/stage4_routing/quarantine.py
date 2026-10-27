from __future__ import annotations

import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from haulitz.db.models import QuarantineEntry

async def quarantine_document(session: AsyncSession, document_id: int, reason: str, violation_codes: list[str] | None = None) -> QuarantineEntry:
    entry = QuarantineEntry(
        document_id=document_id,
        reason=reason,
        violation_codes=violation_codes or []
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return entry

async def resolve_quarantine(session: AsyncSession, quarantine_id: int, operator_notes: str, resolved_by: str = 'operator') -> QuarantineEntry:
    result = await session.execute(select(QuarantineEntry).where(QuarantineEntry.id == quarantine_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise ValueError(f"QuarantineEntry {quarantine_id} not found")
        
    entry.resolved = True
    entry.resolved_at = datetime.datetime.utcnow()
    entry.resolved_by = resolved_by
    entry.operator_notes = operator_notes
    
    await session.commit()
    await session.refresh(entry)
    return entry

async def list_quarantined(session: AsyncSession, include_resolved: bool = False) -> list[QuarantineEntry]:
    stmt = select(QuarantineEntry)
    if not include_resolved:
        stmt = stmt.where(QuarantineEntry.resolved == False)
    
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_quarantine_entry(session: AsyncSession, quarantine_id: int) -> QuarantineEntry | None:
    result = await session.execute(select(QuarantineEntry).where(QuarantineEntry.id == quarantine_id))
    return result.scalar_one_or_none()
