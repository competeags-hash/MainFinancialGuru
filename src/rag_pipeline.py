"""
RAG pipeline — ties retrieval + LLM generation together.

Phase 2: real FAISS retrieval with relevance-threshold fallback.
"""

from __future__ import annotations

from src.prompts import build_prompt, WEAK_CONTEXT_NOTICE
from src.llm import generate
from src.config import DEFAULT_LLM_MODE, FAISS_INDEX_DIR


def answer(query: str, mode: str | None = None) -> str:
    """
    End-to-end pipeline: retrieve context → build prompt → generate.

    Behavior rules (from the build plan):
      • Good retrieval  → answer grounded in context
      • Weak retrieval  → prepend notice, answer from general knowledge
    """
    mode = mode or DEFAULT_LLM_MODE

    context, sources = _retrieve(query)

    prompt = build_prompt(question=query, context=context)
    answer_text = generate(prompt, mode=mode)

    # If retrieval was weak, prepend the notice
    if context is None:
        answer_text = WEAK_CONTEXT_NOTICE + answer_text

    # Append source citations if we have them
    if sources:
        citation_lines = "\n\n---\n📚 **Sources used:**\n"
        for src in sources:
            citation_lines += f"- {src['doc_id']} (dist: {src['distance']:.3f})\n"
        answer_text += citation_lines

    return answer_text


def _retrieve(query: str) -> tuple[str | None, list[dict]]:
    """
    Attempt retrieval from FAISS.

    Returns (context_string | None, source_list).
    """
    # Check if a FAISS index exists on disk
    index_path = FAISS_INDEX_DIR / "index.faiss"
    if not index_path.exists():
        return None, []

    try:
        from src.retriever import retrieve
        metadatas, distances = retrieve(query)
    except Exception as e:
        print(f"[rag_pipeline] Retrieval error: {e}")
        return None, []

    if not metadatas:
        return None, []

    # Build context from retrieved chunks
    context_parts = []
    sources = []
    for meta, dist in zip(metadatas, distances):
        context_parts.append(meta["text"])
        sources.append({
            "doc_id": meta.get("doc_id", "unknown"),
            "source": meta.get("source", ""),
            "distance": dist,
        })

    context = "\n\n".join(context_parts)
    return context, sources
