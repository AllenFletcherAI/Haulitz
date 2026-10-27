"""Centralized application configuration loaded from environment / .env file."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application-wide settings. Every value can be overridden via env var."""

    # ── Gemini AI ─────────────────────────────────────────
    gemini_api_key: str = ""
    gemini_model_fast: str = "gemini-3.8-flash"
    gemini_model_pro: str = "gemini-3.8-pro"

    # ── Pipeline Thresholds ───────────────────────────────
    confidence_threshold: float = 0.90

    # ── FMCSA ─────────────────────────────────────────────
    fmcsa_live: bool = False

    # ── Database ──────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./haulitz.db"

    # ── Storage ───────────────────────────────────────────
    upload_dir: Path = Path("./uploads")

    # ── Server ────────────────────────────────────────────
    host: str = "127.0.0.1"
    port: int = 8000

    # ── Freight Compliance Constants ──────────────────────
    min_cargo_insurance: int = 100_000       # USD
    min_auto_liability: int = 1_000_000      # USD
    max_weight_lbs: int = 45_000             # Federal bridge-law limit

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()