"""Hybrid keyword + multilingual embedding search over a recipe collection."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from .data import Recipe
from .embeddings import DEFAULT_MODEL, load_or_create_embeddings


_TOKEN_RE = re.compile(r"[^\W_]+", flags=re.UNICODE)
_STOPWORDS = {
    "и", "в", "на", "с", "со", "по", "для", "из", "от", "до", "к", "у", "о", "об",
    "the", "a", "an", "and", "or", "with", "for", "of", "to", "in", "on", "at",
}


@dataclass(frozen=True, slots=True)
class SearchResult:
    recipe: Recipe
    score: float


def tokenize(text: str) -> set[str]:
    return {token.lower() for token in _TOKEN_RE.findall(text) if token.lower() not in _STOPWORDS and len(token) > 1}


class RecipeSearch:
    """Search engine. Inject ``model`` and ``embeddings`` for deterministic tests."""

    def __init__(
        self,
        recipes: Sequence[Recipe],
        model: Any,
        embeddings: np.ndarray,
        *,
        model_name: str = DEFAULT_MODEL,
    ) -> None:
        if not recipes:
            raise ValueError("RecipeSearch requires at least one recipe.")
        vectors = np.asarray(embeddings, dtype=np.float32)
        if vectors.ndim != 2 or vectors.shape[0] != len(recipes):
            raise ValueError("Embedding matrix must have one row per recipe.")
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.recipes = tuple(recipes)
        self.model = model
        self.embeddings = vectors / norms
        self.model_name = model_name
        self._tokens = tuple(tokenize(r.searchable_text) for r in self.recipes)

    @classmethod
    def from_csv(
        cls,
        csv_path: str,
        *,
        model_name: str = DEFAULT_MODEL,
        cache_dir: str = "cache",
    ) -> "RecipeSearch":
        from sentence_transformers import SentenceTransformer
        from .data import load_recipes

        recipes, digest = load_recipes(csv_path)
        model = SentenceTransformer(model_name)
        vectors = load_or_create_embeddings(
            recipes,
            model,
            model_name=model_name,
            dataset_sha256=digest,
            cache_dir=cache_dir,
        )
        return cls(recipes, model, vectors, model_name=model_name)

    def find_recipes(self, query: str, top_n: int = 5) -> list[SearchResult]:
        query = (query or "").strip()
        if not query:
            return []
        if top_n < 1:
            raise ValueError("top_n must be at least 1")

        query_vector = self.model.encode(
            [query], convert_to_numpy=True, normalize_embeddings=True
        )
        query_vector = np.asarray(query_vector, dtype=np.float32).reshape(1, -1)
        if query_vector.shape[1] != self.embeddings.shape[1]:
            raise ValueError("Query and recipe embedding dimensions do not match.")
        scores = (self.embeddings @ query_vector[0]).astype(np.float32)

        query_tokens = tokenize(query)
        if query_tokens:
            all_match = [i for i, tokens in enumerate(self._tokens) if query_tokens.issubset(tokens)]
            any_match = [i for i, tokens in enumerate(self._tokens) if query_tokens.intersection(tokens)]
            if len(all_match) >= top_n:
                candidates = all_match
            elif len(any_match) >= top_n:
                candidates = any_match
            else:
                # Avoid losing semantically relevant matches on inflection or synonyms.
                candidates = list(range(len(self.recipes)))
        else:
            candidates = list(range(len(self.recipes)))

        ranked = sorted(candidates, key=lambda idx: float(scores[idx]), reverse=True)[:top_n]
        return [SearchResult(self.recipes[idx], float(scores[idx])) for idx in ranked]
