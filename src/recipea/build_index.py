"""Precompute recipe embeddings without starting the Telegram polling loop."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from .data import load_recipes
from .embeddings import DEFAULT_MODEL, load_or_create_embeddings


def main() -> None:
    load_dotenv()
    dataset_path = Path(os.getenv("RECIPE_DATASET_PATH", "data/sample_recipes.csv"))
    model_name = os.getenv("EMBEDDING_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    cache_dir = Path(os.getenv("EMBEDDING_CACHE_DIR", "cache"))
    recipes, digest = load_recipes(dataset_path)
    model = SentenceTransformer(model_name)
    vectors = load_or_create_embeddings(
        recipes,
        model,
        model_name=model_name,
        dataset_sha256=digest,
        cache_dir=cache_dir,
    )
    print(f"Indexed {len(recipes)} recipes; embedding matrix shape: {vectors.shape}.")
    print(f"Cache directory: {cache_dir.resolve()}")


if __name__ == "__main__":
    main()
