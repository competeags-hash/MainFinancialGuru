"""
Text cleaning — normalise whitespace and filter low-quality documents.
"""

from __future__ import annotations

import re

# Minimum character count to keep a document
MIN_DOC_CHARS = 500


def clean_text(text: str) -> str:
    """
    Collapse whitespace, strip non-text artefacts, and normalise.

    Returns cleaned text (may be empty if junk-only).
    """
    # Remove common web artefacts
    text = re.sub(r"(cookie|subscribe|newsletter|advertisement|sign up)", "", text, flags=re.IGNORECASE)
    # Collapse multiple whitespace / newlines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(lines)
    return text.strip()


def is_quality(text: str) -> bool:
    """Return True if text passes minimum-quality bar."""
    return len(text) >= MIN_DOC_CHARS


def clean_documents(docs: list[dict]) -> list[dict]:
    """
    Clean and filter a list of doc dicts (in-place text replacement).

    Returns only docs that pass the quality bar.
    """
    cleaned: list[dict] = []
    for doc in docs:
        doc["text"] = clean_text(doc["text"])
        if is_quality(doc["text"]):
            cleaned.append(doc)
        else:
            print(f"  ⚠ Discarded (too short): {doc['doc_id']}")
    print(f"[cleaners] {len(cleaned)}/{len(docs)} docs passed quality filter")
    return cleaned
