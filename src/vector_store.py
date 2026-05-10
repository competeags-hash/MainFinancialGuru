"""
FAISS vector store wrapper.

Provides:
    add(embeddings, metadatas)
    search(query_embedding, k) -> (metadatas, distances)
    save() / load()
"""

from __future__ import annotations

import pickle
from pathlib import Path

import faiss
import numpy as np

from src.config import EMBEDDING_DIM, FAISS_INDEX_DIR, METADATA_PKL


class VectorStore:
    """Thin wrapper around a FAISS IndexFlatL2 + aligned metadata list."""

    def __init__(self):
        self.index = faiss.IndexFlatL2(EMBEDDING_DIM)
        self.metadatas: list[dict] = []

    # ------------------------------------------------------------------
    def add(self, embeddings: np.ndarray, metadatas: list[dict]) -> None:
        """Insert vectors and their aligned metadata."""
        assert len(embeddings) == len(metadatas), "embeddings/metadatas length mismatch"
        self.index.add(embeddings)
        self.metadatas.extend(metadatas)

    # ------------------------------------------------------------------
    def search(self, query_embedding: np.ndarray, k: int = 5
               ) -> tuple[list[dict], list[float]]:
        """
        Return the top-k closest metadatas and their L2 distances.
        """
        k = min(k, self.index.ntotal)
        if k == 0:
            return [], []
        distances, indices = self.index.search(query_embedding, k)
        results_meta = [self.metadatas[i] for i in indices[0]]
        results_dist = distances[0].tolist()
        return results_meta, results_dist

    # ------------------------------------------------------------------
    def save(self) -> None:
        """Persist index and metadata to disk."""
        FAISS_INDEX_DIR.mkdir(parents=True, exist_ok=True)
        index_path = FAISS_INDEX_DIR / "index.faiss"
        faiss.write_index(self.index, str(index_path))

        with open(METADATA_PKL, "wb") as f:
            pickle.dump(self.metadatas, f)

        print(f"[vector_store] Saved {self.index.ntotal} vectors → {index_path}")

    # ------------------------------------------------------------------
    @classmethod
    def load(cls) -> "VectorStore":
        """Load a previously saved index + metadata from disk."""
        index_path = FAISS_INDEX_DIR / "index.faiss"
        if not index_path.exists():
            raise FileNotFoundError(
                f"No FAISS index found at {index_path}. "
                "Run build_index.py first."
            )
        store = cls.__new__(cls)
        store.index = faiss.read_index(str(index_path))

        with open(METADATA_PKL, "rb") as f:
            store.metadatas = pickle.load(f)

        print(f"[vector_store] Loaded {store.index.ntotal} vectors from disk")
        return store
