#!/usr/bin/env python3
"""
build_index.py — Ingest -> Clean -> Chunk -> Embed -> Build FAISS index.

Usage:
    python build_index.py
    python build_index.py --raw-dir data/raw
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# Force UTF-8 stdout on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.ingest import ingest_documents
from src.cleaners import clean_documents
from src.chunking import chunk_documents
from src.embedder import embed_texts
from src.vector_store import VectorStore


def main():
    parser = argparse.ArgumentParser(description="Build the FAISS index from raw documents")
    parser.add_argument("--raw-dir", type=str, default=None,
                        help="Path to raw documents (default: data/raw)")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir) if args.raw_dir else None

    print("=" * 60)
    print("FINANCIAL GURU AI -- INDEX BUILDER")
    print("=" * 60)

    t0 = time.time()

    # 1. Ingest
    print("\n[Step 1] Ingesting documents ...")
    docs = ingest_documents(raw_dir)
    if not docs:
        print("[ERROR] No documents found. Add files to data/raw/ first.")
        return

    # 2. Clean
    print("\n[Step 2] Cleaning ...")
    docs = clean_documents(docs)
    if not docs:
        print("[ERROR] All documents were filtered out (too short).")
        return

    # 3. Chunk
    print("\n[Step 3] Chunking ...")
    chunks = chunk_documents(docs)

    # 4. Embed
    print("\n[Step 4] Embedding chunks ...")
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    # 5. Store
    print("\n[Step 5] Building FAISS index ...")
    store = VectorStore()
    store.add(embeddings, chunks)
    store.save()

    elapsed = time.time() - t0
    print(f"\n{'=' * 60}")
    print(f"[OK] Index built successfully in {elapsed:.1f}s")
    print(f"   Documents:  {len(docs)}")
    print(f"   Chunks:     {len(chunks)}")
    print(f"   Vectors:    {store.index.ntotal}")
    print(f"   Dimensions: {embeddings.shape[1]}")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
