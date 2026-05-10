"""
Financial Guru AI — Gradio Chat UI (Phase 1 MVP)

A simple textbox → answer interface wired to the RAG pipeline.
"""

import gradio as gr
from src.rag_pipeline import answer


def respond(message: str, history: list) -> str:
    """Gradio callback — forwards the user message to the RAG pipeline."""
    return answer(message)


# ── Build the Gradio app ─────────────────────────────────────────────
with gr.Blocks(
    title="Financial Guru AI",
    theme=gr.themes.Soft(primary_hue="emerald"),
) as demo:
    gr.Markdown(
        "# 💰 Financial Guru AI\n"
        "Ask me anything about personal finance, investing, or economics. "
        "I'll explain it step-by-step like a patient teacher.\n\n"
        "*⚠️ This is an educational tool — not personalised investment advice.*"
    )
    chatbot = gr.ChatInterface(
        fn=respond,
        examples=[
            "Explain inflation like I'm 15",
            "What is compound interest and why does it matter?",
            "How do index funds work?",
            "What's the difference between stocks and bonds?",
        ],
        chatbot=gr.Chatbot(height=480),
    )

if __name__ == "__main__":
    demo.launch()
