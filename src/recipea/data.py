"""Recipe dataset loading and normalization helpers."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import pandas as pd


@dataclass(frozen=True, slots=True)
class Recipe:
    """Normalized recipe record used by the search and Telegram layers."""

    name: str
    ingredients: tuple[str, ...]
    instructions: str
    cook_time: str = ""
    servings: str = ""
    difficulty: str = ""
    source_id: str = ""

    @property
    def searchable_text(self) -> str:
        """Weighted text representation: ingredients receive extra emphasis."""
        name = self.name.strip().lower()
        ingredients = " ".join(self.ingredients).strip().lower()
        instructions = self.instructions.strip().lower()
        return " ".join(
            part
            for part in (
                " ".join([name] * 2),
                " ".join([ingredients] * 3),
                " ".join([instructions] * 2),
            )
            if part
        )


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def parse_ingredients(value: Any) -> tuple[str, ...]:
    """Parse list-like ingredient values without using unsafe eval().

    Supports Python/JSON list strings, pipe/semicolon/comma separated text,
    already-parsed lists, and missing values.
    """
    if _is_missing(value):
        return ()
    if isinstance(value, (list, tuple, set)):
        items = list(value)
    else:
        raw = str(value).strip()
        if not raw:
            return ()
        parsed: Any = None
        if raw.startswith(("[", "(")):
            try:
                parsed = ast.literal_eval(raw)
            except (ValueError, SyntaxError):
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError:
                    parsed = None
        if isinstance(parsed, (list, tuple, set)):
            items = list(parsed)
        else:
            items = re.split(r"[|;\n]+", raw)
            if len(items) == 1 and "," in raw:
                items = raw.split(",")
    cleaned = []
    for item in items:
        if _is_missing(item):
            continue
        text = re.sub(r"\s+", " ", str(item)).strip(" \t\r\n•-–")
        if text:
            cleaned.append(text)
    # Keep order while removing exact duplicates.
    return tuple(dict.fromkeys(cleaned))


def _pick_column(columns: Iterable[str], aliases: tuple[str, ...], *, required: bool) -> str | None:
    lookup = {str(c).strip().lower(): str(c) for c in columns}
    for alias in aliases:
        if alias in lookup:
            return lookup[alias]
    if required:
        raise ValueError(
            f"Required dataset column not found. Expected one of: {', '.join(aliases)}. "
            f"Available columns: {', '.join(map(str, columns))}"
        )
    return None


def _text(value: Any) -> str:
    if _is_missing(value):
        return ""
    if isinstance(value, (list, tuple)):
        return "\n".join(str(item).strip() for item in value if str(item).strip())
    return re.sub(r"\s+", " ", str(value)).strip()


def load_recipes(csv_path: str | Path) -> tuple[list[Recipe], str]:
    """Load a CSV file and normalize common column-name variants.

    The report's source listing uses both ``nor_ingridients`` and
    ``pure_ingridients`` spellings. Those legacy names are accepted alongside
    correctly spelled alternatives.
    """
    path = Path(csv_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(
            f"Recipe dataset not found: {path}. Set RECIPE_DATASET_PATH or use "
            "the included data/sample_recipes.csv."
        )
    frame = pd.read_csv(path, encoding="utf-8-sig", dtype=object, keep_default_na=False)
    if frame.empty:
        raise ValueError(f"Recipe dataset is empty: {path}")

    name_col = _pick_column(frame.columns, ("name", "recipe_name", "title"), required=True)
    ingredient_col = _pick_column(
        frame.columns,
        (
            "nor_ingridients", "normalized_ingredients", "ingredients",
            "pure_ingridients", "pure_ingredients", "ingredient_list",
        ),
        required=False,
    )
    instruction_col = _pick_column(
        frame.columns, ("instructions", "directions", "steps", "preparation"), required=False
    )
    time_col = _pick_column(frame.columns, ("cook_time", "cooking_time", "total_time", "time"), required=False)
    servings_col = _pick_column(frame.columns, ("servings", "yield", "portions"), required=False)
    difficulty_col = _pick_column(frame.columns, ("difficulty", "complexity"), required=False)
    id_col = _pick_column(frame.columns, ("id", "recipe_id"), required=False)

    recipes: list[Recipe] = []
    for index, row in frame.iterrows():
        name = _text(row[name_col])
        if not name:
            continue
        ingredients = parse_ingredients(row[ingredient_col]) if ingredient_col else ()
        instructions = _text(row[instruction_col]) if instruction_col else ""
        recipes.append(
            Recipe(
                name=name,
                ingredients=ingredients,
                instructions=instructions,
                cook_time=_text(row[time_col]) if time_col else "",
                servings=_text(row[servings_col]) if servings_col else "",
                difficulty=_text(row[difficulty_col]) if difficulty_col else "",
                source_id=_text(row[id_col]) if id_col else str(index),
            )
        )
    if not recipes:
        raise ValueError("No valid recipes found: every row has an empty recipe name.")

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return recipes, digest
