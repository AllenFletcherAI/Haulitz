"""Tests for Stage 1 — Ingest, Classify & Pre-Flight."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from haulitz.db.models import Document
from haulitz.stage1_ingest.dedup import check_duplicate, compute_sha256
from haulitz.stage1_ingest.page_isolator import get_page_count, normalize_image, render_page
from haulitz.stage1_ingest.validator import validate_file


# ── Validator tests ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_validate_pdf_magic_bytes():
    """A minimal valid PDF passes magic-byte validation."""
    pdf_bytes = b"%PDF-1.4 minimal valid header\n%%EOF"
    ok, mime, err = await validate_file(pdf_bytes, "test.pdf")
    assert ok is True
    assert mime == "application/pdf"
    assert err == ""


@pytest.mark.asyncio
async def test_validate_png_magic_bytes():
    """A valid PNG file passes validation."""
    img = Image.new("RGB", (2, 2), color="red")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    ok, mime, err = await validate_file(png_bytes, "test.png")
    assert ok is True
    assert mime == "image/png"


@pytest.mark.asyncio
async def test_validate_invalid_file():
    """Random bytes should fail validation."""
    ok, _mime, err = await validate_file(b"this is not a real file", "garbage.bin")
    assert ok is False
    assert "Unsupported" in err or "MIME" in err


@pytest.mark.asyncio
async def test_validate_empty_file():
    """Empty bytes should fail validation."""
    ok, _mime, err = await validate_file(b"", "empty.pdf")
    assert ok is False
    assert "empty" in err.lower()


# ── Dedup tests ───────────────────────────────────────────────────────────────


def test_sha256_computation():
    """Known input produces expected hash."""
    data = b"test data"
    expected = "916f0027a575074ce72a331777c3478d6513f786a591bd892da1a577bf2335f9"
    assert compute_sha256(data) == expected


def test_sha256_deterministic():
    """Same input always produces same hash."""
    data = b"haulitz freight pipeline"
    assert compute_sha256(data) == compute_sha256(data)


@pytest.mark.asyncio
async def test_dedup_new_document(session):
    """A new SHA256 returns None (not a duplicate)."""
    result = await check_duplicate("abc123deadbeef", session)
    assert result is None


@pytest.mark.asyncio
async def test_dedup_existing_document(session):
    """Inserting a Document then checking returns it."""
    doc = Document(
        filename="test.pdf",
        sha256="dedup_test_hash_001",
        mime_type="application/pdf",
        file_size=1024,
        upload_path="/tmp/test.pdf",
        status="ingested",
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    found = await check_duplicate("dedup_test_hash_001", session)
    assert found is not None
    assert found.id == doc.id


# ── Page isolator tests ──────────────────────────────────────────────────────


def test_page_count_image():
    """Image files return page_count = 1."""
    img = Image.new("RGB", (10, 10))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    assert get_page_count(buf.getvalue(), "image/png") == 1


def test_normalize_image():
    """Pillow normalization produces valid PNG output."""
    img = Image.new("RGBA", (100, 100), color=(255, 0, 0, 128))
    buf = io.BytesIO()
    img.save(buf, format="PNG")

    result = normalize_image(buf.getvalue())
    assert len(result) > 0
    # Verify it's valid PNG
    out_img = Image.open(io.BytesIO(result))
    assert out_img.mode == "RGB"


def test_render_page_image_passthrough():
    """For non-PDF images, render_page returns the bytes as-is."""
    img = Image.new("RGB", (50, 50))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    raw = buf.getvalue()

    result = render_page(raw, "image/jpeg", page_num=0)
    assert result == raw
