"""Safe, reproducible embedding cache for the pretrained sentence model."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from .data import Recipe


DEFAULT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def _normalize(matrix: np.ndarray) -> np.ndarray:
    matrix = np.asarray(matrix, dtype=np.float32)
    if matrix.ndim != 2:
        raise ValueError("Embeddings must be a two-dimensional array.")
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


def load_or_create_embeddings(
    recipes: Sequence[Recipe],
    model: Any,
    *,
    model_name: str,
    dataset_sha256: str,
    cache_dir: str | Path,
    batch_size: int = 64,
) -> np.ndarray:
    """Load cached .npy vectors only when model and dataset fingerprints match.

    NumPy's allow_pickle=False is used on reads; cache files are generated locally.
    This avoids loading arbitrary Python objects from a pickle file.
    """
    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)
    vector_file = cache_path / "recipe_embeddings.npy"
    metadata_file = cache_path / "recipe_embeddings.json"
    expected = {
        "model_name": model_name,
        "dataset_sha256": dataset_sha256,
        "recipe_count": len(recipes),
    }

    if vector_file.is_file() and metadata_file.is_file():
        try:
            metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
            vectors = np.load(vector_file, allow_pickle=False)
            if metadata == expected and vectors.ndim == 2 and vectors.shape[0] == len(recipes):
                return _normalize(vectors)
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    texts = [recipe.searchable_text for recipe in recipes]
    encoded = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    vectors = _normalize(np.asarray(encoded, dtype=np.float32))
    if vectors.shape[0] != len(recipes):
        raise ValueError("The embedding model returned a different number of vectors than recipes.")

    temporary_vectors = vector_file.with_suffix(".npy.tmp")
    temporary_metadata = metadata_file.with_suffix(".json.tmp")
    with temporary_vectors.open("wb") as handle:
        np.save(handle, vectors, allow_pickle=False)
    temporary_metadata.write_text(json.dumps(expected, indent=2), encoding="utf-8")
    os.replace(temporary_vectors, vector_file)
    os.replace(temporary_metadata, metadata_file)
    return vectors
