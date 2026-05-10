"""
Centralised configuration for Financial Guru AI.

All tuneable knobs live here so the rest of the code-base stays clean.
"""

from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATA_VERSIONS_DIR = PROJECT_ROOT / "data" / "versions"
EMBEDDINGS_DIR = PROJECT_ROOT / "embeddings"
FAISS_INDEX_DIR = EMBEDDINGS_DIR / "faiss_index"
METADATA_PKL = EMBEDDINGS_DIR / "metadata.pkl"
BENCHMARKS_DIR = PROJECT_ROOT / "benchmarks"

# ── LLM ──────────────────────────────────────────────────────────────
LOCAL_LLM_MODEL = "google/flan-t5-small"  # CPU-friendly default
LLM_MAX_NEW_TOKENS = 512

# ── Embeddings ───────────────────────────────────────────────────────
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# ── Chunking ─────────────────────────────────────────────────────────
CHUNK_SIZE_WORDS = 300
CHUNK_OVERLAP_WORDS = 40

# ── Retrieval ────────────────────────────────────────────────────────
TOP_K = 5
RELEVANCE_THRESHOLD = 1.2  # Max L2 distance; chunks above this are "irrelevant"

# ── LLM mode ─────────────────────────────────────────────────────────
DEFAULT_LLM_MODE = "local"  # "local" | "api"
