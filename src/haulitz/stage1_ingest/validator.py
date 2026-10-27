from __future__ import annotations

import magic

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_MIME_TYPES = {"application/pdf", "image/png", "image/jpeg"}

async def validate_file(file_bytes: bytes, filename: str) -> tuple[bool, str, str]:
    """
    Validates a file based on magic bytes, size, and allowed types.
    """
    if not file_bytes:
        return False, "", "File is empty."

    if len(file_bytes) > MAX_FILE_SIZE:
        return False, "", "File is too large (exceeds 50MB)."

    try:
        mime_type = magic.from_buffer(file_bytes, mime=True)
    except Exception as e:
        return False, "", f"Could not determine MIME type: {e}"

    if mime_type not in ALLOWED_MIME_TYPES:
        return False, mime_type, f"Unsupported MIME type: {mime_type}. Allowed: {', '.join(ALLOWED_MIME_TYPES)}."

    return True, mime_type, ""
