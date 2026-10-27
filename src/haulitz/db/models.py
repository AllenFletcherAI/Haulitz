"""SQLAlchemy ORM models for the Haulitz pipeline.

All tables are dialect-agnostic — swap DATABASE_URL to PostgreSQL without schema changes.
AuditLedger is append-only by design (no UPDATE/DELETE in application code).
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, relationship

# SQLAlchemy 2.0 JSON type that works across SQLite & PostgreSQL
from sqlalchemy.types import JSON


class Base(DeclarativeBase):
    """Shared declarative base for all Haulitz ORM models."""


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ── Documents ─────────────────────────────────────────────────────────────────


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(512), nullable=False)
    sha256 = Column(String(64), nullable=False, unique=True, index=True)
    mime_type = Column(String(128), nullable=False)
    file_size = Column(Integer, nullable=False)
    doc_type = Column(String(64), nullable=True)  # rate_confirmation | bol | pod | invoice | unknown
    page_count = Column(Integer, default=1)
    status = Column(
        String(32), default="ingested"
    )  # ingested → classified → extracted → audited → dispatched | quarantined
    upload_path = Column(String(1024), nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    # relationships
    extractions = relationship("Extraction", back_populates="document", cascade="all, delete-orphan")
    quarantine_entries = relationship("QuarantineEntry", back_populates="document", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_documents_status", "status"),)


# ── Extractions ───────────────────────────────────────────────────────────────


class Extraction(Base):
    __tablename__ = "extractions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    extracted_data = Column(JSON, nullable=False)
    field_confidences = Column(JSON, nullable=True)
    overall_confidence = Column(Float, nullable=False, default=0.0)
    model_used = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    document = relationship("Document", back_populates="extractions")
    audit_results = relationship("AuditResult", back_populates="extraction", cascade="all, delete-orphan")


# ── Audit Results ─────────────────────────────────────────────────────────────


class AuditResult(Base):
    __tablename__ = "audit_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    extraction_id = Column(Integer, ForeignKey("extractions.id"), nullable=False, index=True)
    checks = Column(JSON, nullable=False)  # [{check, passed, detail}]
    passed = Column(Boolean, nullable=False, default=False)
    violations = Column(JSON, nullable=True)  # [{code, message, severity}]
    created_at = Column(DateTime, default=_utcnow)

    extraction = relationship("Extraction", back_populates="audit_results")


# ── Quarantine ────────────────────────────────────────────────────────────────


class QuarantineEntry(Base):
    __tablename__ = "quarantine_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    reason = Column(Text, nullable=False)
    violation_codes = Column(JSON, nullable=True)
    resolved = Column(Boolean, default=False)
    operator_notes = Column(Text, nullable=True)
    resolved_by = Column(String(128), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    document = relationship("Document", back_populates="quarantine_entries")


# ── Dispatch Records ─────────────────────────────────────────────────────────


class DispatchRecord(Base):
    __tablename__ = "dispatch_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    extraction_id = Column(Integer, ForeignKey("extractions.id"), nullable=False, index=True)
    tms_load_id = Column(String(64), nullable=True)
    tms_payload = Column(JSON, nullable=False)
    tms_response = Column(JSON, nullable=True)
    status = Column(String(32), default="pending")  # pending → dispatched | failed | confirmed
    dispatched_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow)


# ── Immutable Audit Ledger ────────────────────────────────────────────────────


class AuditLedger(Base):
    """Append-only event log. Application code must NEVER issue UPDATE or DELETE."""

    __tablename__ = "audit_ledger"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(64), nullable=False)  # document.ingested, extraction.completed, …
    document_id = Column(Integer, nullable=True)
    extraction_id = Column(Integer, nullable=True)
    actor = Column(String(128), default="system")
    payload = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    __table_args__ = (
        Index("ix_audit_ledger_event_type", "event_type"),
        Index("ix_audit_ledger_document_id", "document_id"),
    )
