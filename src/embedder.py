"""
Embedding generation using sentence-transformers (all-MiniLM-L6-v2).

Provides a lazy-loaded singleton so the model is downloaded/loaded once.
"""

from __future__ import annotations

import numpy as np

from src.config import EMBEDDING_MODEL

# Module-level cache
_model = None


def _load_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        print(f"[embedder] Loading embedding model: {EMBEDDING_MODEL} …")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        print("[embedder] Model loaded ✓")
    return _model


def embed_texts(texts: list[str], batch_size: int = 64) -> np.ndarray:
    """
    Encode a list of texts into embedding vectors.

    Returns an (N, 384) float32 numpy array.
    """
    model = _load_model()
    embeddings = model.encode(texts, batch_size=batch_size,
                              show_progress_bar=True, convert_to_numpy=True)
    return embeddings.astype(np.float32)


def embed_query(query: str) -> np.ndarray:
    """
    Encode a single query string.

    Returns a (1, 384) float32 numpy array.
    """
    model = _load_model()
    vec = model.encode([query], convert_to_numpy=True)
    return vec.astype(np.float32)
