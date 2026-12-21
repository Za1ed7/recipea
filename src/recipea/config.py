"""Environment-based application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .embeddings import DEFAULT_MODEL


@dataclass(frozen=True, slots=True)
class Settings:
    telegram_bot_token: str
    dataset_path: Path
    model_name: str
    cache_dir: Path
    top_results: int = 5
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            raise ValueError("TELEGRAM_BOT_TOKEN is missing. Create a .env file from .env.example.")
        top_results = int(os.getenv("TOP_RESULTS", "5"))
        if not 1 <= top_results <= 10:
            raise ValueError("TOP_RESULTS must be between 1 and 10.")
        return cls(
            telegram_bot_token=token,
            dataset_path=Path(os.getenv("RECIPE_DATASET_PATH", "data/sample_recipes.csv")),
            model_name=os.getenv("EMBEDDING_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
            cache_dir=Path(os.getenv("EMBEDDING_CACHE_DIR", "cache")),
            top_results=top_results,
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )
