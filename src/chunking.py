"""
Text chunking — split documents into ~300-word chunks with 40-word overlap.

Each chunk carries metadata: doc_id, chunk_id, source, date, text.
"""

from __future__ import annotations

from src.config import CHUNK_SIZE_WORDS, CHUNK_OVERLAP_WORDS


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE_WORDS,
               overlap: int = CHUNK_OVERLAP_WORDS) -> list[str]:
    """
    Split *text* into word-based chunks with overlap.

    Returns a list of chunk strings.
    """
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap  # slide window

    return chunks


def chunk_documents(docs: list[dict]) -> list[dict]:
    """
    Chunk every document and return a flat list of chunk dicts.

    Each dict has: doc_id, chunk_id, source, date, text.
    """
    all_chunks: list[dict] = []

    for doc in docs:
        texts = chunk_text(doc["text"])
        for i, text in enumerate(texts):
            all_chunks.append({
                "doc_id": doc["doc_id"],
                "chunk_id": f"{doc['doc_id']}_chunk_{i}",
                "source": doc.get("source", ""),
                "date": doc.get("date", ""),
                "text": text,
            })

    print(f"[chunking] {len(docs)} docs → {len(all_chunks)} chunks "
          f"(size={CHUNK_SIZE_WORDS}w, overlap={CHUNK_OVERLAP_WORDS}w)")
    return all_chunks
