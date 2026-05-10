# Financial Guru AI

A finance-focused AI assistant that explains concepts clearly, answers follow-ups, and grounds answers in a curated knowledge base (RAG).

## Quick start

```bash
# 1. Create & activate a virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Gradio UI
python app.py
```

## Project structure

```
├── app.py                 # Gradio chat UI (entry point)
├── requirements.txt
├── README.md
├── data/
│   ├── raw/               # pdf / html / txt sources
│   ├── processed/         # cleaned text
│   └── versions/          # versioned snapshots
├── embeddings/
│   ├── faiss_index/
│   └── metadata.pkl
├── src/
│   ├── config.py          # all tuneable settings
│   ├── prompts.py         # system & user prompt templates
│   ├── llm.py             # local (flan-t5) + API LLM wrapper
│   ├── rag_pipeline.py    # orchestrates retrieval + generation
│   ├── ingest.py          # document ingestion (Phase 2)
│   ├── cleaners.py        # text cleaning (Phase 2)
│   ├── chunking.py        # text chunking (Phase 2)
│   ├── embedder.py        # embedding generation (Phase 2)
│   ├── vector_store.py    # FAISS wrapper (Phase 2)
│   ├── retriever.py       # semantic retrieval (Phase 2)
│   └── evaluate.py        # evaluation harness (Phase 4)
└── benchmarks/
    └── finance_eval.jsonl
```

## Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| 0 | Project scaffold & deps | ✅ Done |
| 1 | MVP guru bot (prompt + local LLM + UI) | ✅ Done |
| 2 | Knowledge base (RAG) with FAISS | 🔲 Next |
| 3 | LoRA fine-tuning | 🔲 Planned |
| 4 | Evaluation & benchmarks | 🔲 Planned |
