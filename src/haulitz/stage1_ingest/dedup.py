from __future__ import annotations

import hashlib
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from haulitz.db.models import Document

def compute_sha256(file_bytes: bytes) -> str:
    """Computes the SHA-256 hash of the given bytes."""
    return hashlib.sha256(file_bytes).hexdigest()

async def check_duplicate(sha256: str, session: AsyncSession) -> Document | None:
    """Checks if a document with the given SHA-256 hash already exists in the database."""
    stmt = select(Document).where(Document.sha256 == sha256).limit(1)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
