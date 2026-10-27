from __future__ import annotations

import httpx
from typing import Optional
from haulitz.config import settings
from .payload import TMSLoadOrder


async def dispatch_to_tms(payload: TMSLoadOrder, tms_base_url: Optional[str] = None) -> dict:
    url = tms_base_url or f"http://{settings.host}:{settings.port}/api/tms/loads"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload.model_dump())
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            # Retry once
            response = await client.post(url, json=payload.model_dump())
            response.raise_for_status()
            return response.json()
