"""
LLM abstraction for Financial Guru AI.

Supports two modes:
  • "local"  — runs google/flan-t5-small on CPU via HuggingFace transformers
  • "api"    — placeholder for a future cloud LLM endpoint
"""

from __future__ import annotations

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from src.config import LOCAL_LLM_MODEL, LLM_MAX_NEW_TOKENS

# ---------------------------------------------------------------------------
# Module-level cache so the model is loaded only once
# ---------------------------------------------------------------------------
_tokenizer = None
_model = None


def _load_local_model():
    """Lazy-load the local LLM (flan-t5-small) on first call."""
    global _tokenizer, _model
    if _tokenizer is None:
        print(f"[llm] Loading local model: {LOCAL_LLM_MODEL} …")
        _tokenizer = AutoTokenizer.from_pretrained(LOCAL_LLM_MODEL)
        _model = AutoModelForSeq2SeqLM.from_pretrained(LOCAL_LLM_MODEL)
        print("[llm] Model loaded ✓")
    return _tokenizer, _model


def generate(prompt: str, mode: str = "local") -> str:
    """
    Generate a response for the given prompt.

    Parameters
    ----------
    prompt : str
        The full prompt (system + user) to send to the model.
    mode : str
        ``"local"`` for the on-device flan-t5-small model,
        ``"api"`` for a future cloud endpoint (currently stubbed).

    Returns
    -------
    str
        The model's generated text.
    """
    if mode == "local":
        return _generate_local(prompt)
    elif mode == "api":
        return _generate_api(prompt)
    else:
        raise ValueError(f"Unknown LLM mode: {mode!r}. Use 'local' or 'api'.")


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _generate_local(prompt: str) -> str:
    tokenizer, model = _load_local_model()
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
    outputs = model.generate(
        **inputs,
        max_new_tokens=LLM_MAX_NEW_TOKENS,
        do_sample=False,
    )
    return tokenizer.decode(outputs[0], skip_special_tokens=True)


def _generate_api(prompt: str) -> str:
    """Stub for a future cloud / API-based LLM."""
    return (
        "[API mode is not configured yet] "
        "Please set up an API key in src/config.py and implement _generate_api()."
    )
