"""Gradio interface for the Intelligent Query System — Hugging Face Spaces entry point."""

import spaces  # must be imported before torch
import gradio as gr

from src.core.query_system import IntelligentQuerySystem
from config import settings


@spaces.GPU
def _zerogpu_startup_check():
    """Never called; ZeroGPU requires one decorated function at startup."""
    return None


def _get_iqs():
    """Lazily initialize the query system."""
    return IntelligentQuerySystem(openai_api_key=settings.OPENAI_API_KEY)


def process_query(query, doc_type, files):
    """Handle a user query: load any uploaded files, then answer."""
    try:
        iqs = _get_iqs()
    except Exception as exc:  # noqa: BLE001
        return f"Error starting query system: {exc}", "0%", "None", "None"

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


demo = gr.Blocks(title="Intelligent Query System")

with demo:
    gr.Markdown("# 🔍 Intelligent Query System")
    gr.Markdown("Ask questions about your insurance and legal documents.")

    with gr.Row():
        with gr.Column():
            query_input = gr.Textbox(
                label="Your Question",
                placeholder="e.g., What is covered under my knee surgery policy?",
                lines=3,
            )
            doc_type = gr.Dropdown(
                choices=["insurance", "legal"],
                value="insurance",
                label="Document Type",
            )
            files_input = gr.File(
                label="Upload Documents (PDF / DOCX / EML / TXT)",
                file_count="multiple",
            )
            submit_btn = gr.Button("Ask Question", variant="primary")

        with gr.Column():
            answer_output = gr.Textbox(label="Answer", lines=5)
            confidence_output = gr.Textbox(label="Confidence")
            sources_output = gr.Textbox(label="Sources")
            clauses_output = gr.Textbox(label="Extracted Clauses", lines=5)

    submit_btn.click(
        fn=process_query,
        inputs=[query_input, doc_type, files_input],
        outputs=[answer_output, confidence_output, sources_output, clauses_output],
    )

demo.queue()
