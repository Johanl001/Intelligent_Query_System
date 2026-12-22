"""Gradio interface for the Intelligent Query System — Hugging Face Spaces entry point."""

import gradio as gr

from src.core.query_system import IntelligentQuerySystem
from config import settings


def _get_iqs():
    """Lazily initialize the query system."""
    return IntelligentQuerySystem(openai_api_key=settings.OPENAI_API_KEY)


def process_query(query, doc_type, files):
    """Handle a user query: load any uploaded files, then answer."""
    iqs = _get_iqs()

    doc_paths = []
    if files:
        for f in files:
            path = f if isinstance(f, str) else getattr(f, "name", str(f))
            doc_paths.append(path)

    if doc_paths:
        try:
            iqs.load_documents(doc_paths)
        except Exception as exc:  # noqa: BLE001
            return (
                f"Error loading documents: {exc}",
                "0%",
                "None",
                "None",
            )

    try:
        result = iqs.query(query, document_type=doc_type)
    except Exception as exc:  # noqa: BLE001
        return (
            f"Error processing query: {exc}",
            "0%",
            "None",
            "None",
        )

    answer = result.answer or "No answer generated."
    confidence = f"{result.confidence * 100:.0f}%"
    sources = "\n".join(result.sources) if result.sources else "None"
    clauses = (
        "\n".join(f"• {c}" for c in result.clauses)
        if result.clauses
        else "None"
    )

    return answer, confidence, sources, clauses


demo = gr.Interface(
    fn=process_query,
    inputs=[
        gr.Textbox(
            label="Your Question",
            placeholder="e.g., What is covered under my knee surgery policy?",
            lines=3,
        ),
        gr.Dropdown(
            choices=["insurance", "legal"],
            value="insurance",
            label="Document Type",
        ),
        gr.File(
            label="Upload Documents (PDF / DOCX / EML / TXT)",
            file_count="multiple",
        ),
    ],
    outputs=[
        gr.Textbox(label="Answer", lines=5),
        gr.Textbox(label="Confidence"),
        gr.Textbox(label="Sources"),
        gr.Textbox(label="Extracted Clauses", lines=5),
    ],
    title="🔍 Intelligent Query System",
    description="Ask questions about your insurance and legal documents.",
)

# HF Spaces automatically launches the `demo` object.
# Do not call demo.launch() here — it conflicts with HF's Node.js proxy.
