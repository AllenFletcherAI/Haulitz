from __future__ import annotations

import functools
from google import genai
from haulitz.config import settings

@functools.cache
def get_gemini_client() -> genai.Client:
    return genai.Client(api_key=settings.gemini_api_key)
