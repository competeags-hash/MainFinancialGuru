"""
Document ingestion — reads PDF, HTML, and plain-text files from data/raw/.

Each document is returned as a dict:
    {"doc_id": str, "source": str, "text": str, "date": str}
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from src.config import DATA_RAW_DIR, DATA_PROCESSED_DIR


# ---------------------------------------------------------------------------
# Reader helpers
# ---------------------------------------------------------------------------

def _read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        print(f"  ⚠ pypdf not installed — skipping {path.name}")
        return ""
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _read_html(path: Path) -> str:
    from bs4 import BeautifulSoup

    raw = path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw, "html.parser")
    # Remove script/style tags
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator="\n")


READERS = {
    ".txt": _read_txt,
    ".pdf": _read_pdf,
    ".html": _read_html,
    ".htm": _read_html,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def ingest_documents(raw_dir: Path | None = None) -> list[dict]:
    """
    Read every supported file in *raw_dir* and return a list of doc dicts.

    Also saves cleaned text copies to ``data/processed/``.
    """
    raw_dir = raw_dir or DATA_RAW_DIR
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Try to load scraper metadata for richer doc info
    metadata_lookup: dict[str, dict] = {}
    metadata_file = raw_dir / "metadata.json"
    if metadata_file.exists():
        try:
            with open(metadata_file, "r", encoding="utf-8") as f:
                for entry in json.load(f):
                    if "filename" in entry:
                        metadata_lookup[entry["filename"]] = entry
        except Exception:
            pass

    docs: list[dict] = []

    for path in sorted(raw_dir.iterdir()):
        if path.suffix.lower() not in READERS:
            continue

        reader = READERS[path.suffix.lower()]
        text = reader(path)

        if not text.strip():
            print(f"  ⚠ Empty after reading: {path.name}")
            continue

        # Build metadata from scraper JSON if available
        meta = metadata_lookup.get(path.name, {})
        doc = {
            "doc_id": path.stem,
            "source": meta.get("url", str(path)),
            "text": text,
            "date": meta.get("published_date", datetime.now().strftime("%Y-%m-%d")),
        }
        docs.append(doc)

        # Save cleaned copy
        out_path = DATA_PROCESSED_DIR / f"{path.stem}.txt"
        out_path.write_text(text, encoding="utf-8")

    print(f"[ingest] Read {len(docs)} documents from {raw_dir}")
    return docs
