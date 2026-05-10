"""
Semantic retriever — embed the query, search FAISS, filter by relevance.
"""

from __future__ import annotations

from src.config import TOP_K, RELEVANCE_THRESHOLD
from src.embedder import embed_query
from src.vector_store import VectorStore

# Module-level cache for the loaded store
_store: VectorStore | None = None


def _get_store() -> VectorStore:
    """Lazy-load the persisted vector store."""
    global _store
    if _store is None:
        _store = VectorStore.load()
    return _store


def retrieve(query: str, k: int = TOP_K,
             threshold: float = RELEVANCE_THRESHOLD
             ) -> tuple[list[dict], list[float]]:
    """
    Retrieve the top-k most relevant chunks for *query*.

    Returns
    -------
    (metadatas, distances)
        Only chunks whose L2 distance ≤ *threshold* are returned.
        If nothing passes, both lists are empty.
    """
    store = _get_store()
    q_vec = embed_query(query)
    metadatas, distances = store.search(q_vec, k=k)

    # Apply relevance threshold
    filtered_meta = []
    filtered_dist = []
    for meta, dist in zip(metadatas, distances):
        if dist <= threshold:
            filtered_meta.append(meta)
            filtered_dist.append(dist)

    return filtered_meta, filtered_dist
