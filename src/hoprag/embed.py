"""Embedding model wrapper.

Loaded once per process: a SentenceTransformer load costs seconds and hundreds
of MB, so constructing one per call would dominate ingestion time.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from .config import get_settings


@lru_cache
def get_model() -> SentenceTransformer:
    s = get_settings()
    return SentenceTransformer(s.embedding_model, device=s.embedding_device)


def encode(texts: list[str], show_progress: bool = False) -> np.ndarray:
    """Embed texts, L2-normalised.

    Normalising at write time means Neo4j's cosine index compares unit vectors,
    so similarity scores are directly comparable across runs. Doing it here
    rather than at query time keeps the two paths from disagreeing.
    """
    s = get_settings()
    vecs = get_model().encode(
        texts,
        batch_size=s.embedding_batch_size,
        normalize_embeddings=True,
        show_progress_bar=show_progress,
        convert_to_numpy=True,
    )
    return vecs.astype(np.float32)


def encode_one(text: str) -> list[float]:
    return encode([text])[0].tolist()
