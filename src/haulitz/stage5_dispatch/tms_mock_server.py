from __future__ import annotations

import asyncio
from datetime import datetime
from fastapi import APIRouter, HTTPException

from .payload import TMSLoadOrder

router = APIRouter(prefix="/api/tms")

_tms_loads: dict[str, dict] = {}


@router.post("/loads")
async def create_load(payload: TMSLoadOrder):
    await asyncio.sleep(0.2)  # Simulate latency
    
    _tms_loads[payload.load_id] = {
        "load": payload.model_dump(),
        "status": "accepted",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    return {
        "load_id": payload.load_id,
        "status": "accepted",
        "timestamp": _tms_loads[payload.load_id]["timestamp"]
    }


@router.get("/loads")
async def list_loads():
    await asyncio.sleep(0.1)
    return list(_tms_loads.values())


@router.get("/loads/{load_id}")
async def get_load(load_id: str):
    await asyncio.sleep(0.1)
    if load_id not in _tms_loads:
        raise HTTPException(status_code=404, detail="Load not found")
    return _tms_loads[load_id]


@router.put("/loads/{load_id}/status")
async def update_load_status(load_id: str, status: str):
    await asyncio.sleep(0.1)
    if load_id not in _tms_loads:
        raise HTTPException(status_code=404, detail="Load not found")
    
    _tms_loads[load_id]["status"] = status
    _tms_loads[load_id]["timestamp"] = datetime.utcnow().isoformat()
    return _tms_loads[load_id]
