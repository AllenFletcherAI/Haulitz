from __future__ import annotations

import io
import pymupdf
from PIL import Image


def get_page_count(file_bytes: bytes, mime_type: str) -> int:
    """Returns the total number of pages in the document."""
    if "pdf" in (mime_type or "").lower():
        try:
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")
            count = len(doc)
            doc.close()
            return count if count > 0 else 1
        except Exception:
            return 1
    return 1


def render_page(file_bytes: bytes, mime_type: str, page_num: int = 1, dpi: int = 200) -> bytes:
    """Renders a specific page of a PDF as PNG bytes (1-indexed).

    If the input is an image (PNG/JPEG), normalizes and returns standard PNG bytes.
    """
    mime = (mime_type or "").lower()

    if "pdf" in mime:
        try:
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")
            total_pages = len(doc)

            # Accept both 1-based (from UI/API: 1..total) and 0-based indexing safely
            idx = page_num - 1 if page_num >= 1 else page_num
            if idx < 0 or idx >= total_pages:
                doc.close()
                raise ValueError(f"Invalid page number {page_num}. Document has {total_pages} page(s).")

            page = doc[idx]
            pix = page.get_pixmap(dpi=dpi)
            png_bytes = pix.tobytes("png")
            doc.close()
            return png_bytes
        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"Error rendering PDF page {page_num}: {e}")

    # For non-PDF image files, normalize and output standard PNG bytes
    return normalize_image(file_bytes)


def normalize_image(image_bytes: bytes) -> bytes:
    """Normalizes an image by converting to RGB and resizing if oversized."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")

        max_dim = 4000
        if img.width > max_dim or img.height > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        out_bytes = io.BytesIO()
        img.save(out_bytes, format="PNG")
        return out_bytes.getvalue()
    except Exception as e:
        raise ValueError(f"Error normalizing image: {e}")