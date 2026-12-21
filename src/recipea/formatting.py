"""Telegram-safe plain-text formatting and pagination."""

from __future__ import annotations

import re

def paginate_text(text: str, limit: int = 3600) -> list[str]:
    """Split long plain text into pages without splitting words where possible."""
    if limit < 100:
        raise ValueError("limit must be at least 100 characters")
    remaining = (text or "").strip()
    if not remaining:
        return [""]
    pages: list[str] = []
    while len(remaining) > limit:
        split_at = remaining.rfind("\n", 0, limit + 1)
        if split_at < limit // 2:
            split_at = remaining.rfind(" ", 0, limit + 1)
        if split_at < limit // 2:
            split_at = limit
        pages.append(remaining[:split_at].rstrip())
        remaining = remaining[split_at:].lstrip()
    if remaining:
        pages.append(remaining)
    return pages


def _steps(instructions: str) -> list[str]:
    raw = (instructions or "").replace("\r", "\n")
    lines = [line.strip(" \t•*-–") for line in raw.split("\n") if line.strip()]
    lines = [re.sub(r"^\s*\d+[.)]\s*", "", line) for line in lines]
    if len(lines) > 1:
        return lines
    # Keep punctuation inside decimal values; split only on sentence-ending punctuation.
    parts = re.split(r"(?<=[.!?])\s+(?=[А-ЯA-Z0-9])", raw.strip())
    parts = [re.sub(r"^\s*\d+[.)]\s*", "", part) for part in parts]
    return [part.strip() for part in parts if part.strip()]
