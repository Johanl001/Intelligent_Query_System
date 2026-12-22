import os
import sys
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Ensure project root is in Python path
sys.path.append(os.path.dirname(__file__))

# Import from src/
from config import settings
from src.core.query_system import IntelligentQuerySystem
from src.utils.logging_config import get_logger

# Logger
logger = get_logger(__name__)

# FastAPI app
app = FastAPI(title="Intelligent Query System API")

# Initialize the Intelligent Query System
iqs = IntelligentQuerySystem(openai_api_key=settings.OPENAI_API_KEY)

# Create a folder for uploaded files
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Serve static files if needed
app.mount("/static", StaticFiles(directory="static"), name="static")


class QueryRequest(BaseModel):
    query: str
    doc_type: str = "insurance"
    files: list[str] | None = None


@app.get("/", response_class=HTMLResponse)
def root():
    """Serve a clean HTML UI for querying."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <title>Intelligent Query System</title>
        <style>
            * { box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                max-width: 800px; margin: 0 auto; padding: 24px; background: #f8fafc; color: #1e293b;
            }
            header { margin-bottom: 32px; }
            h1 { font-size: 28px; margin: 0 0 8px; }
            p.subtitle { margin: 0; color: #64748b; }
            .card {
                background: #ffffff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin-bottom: 24px;
            }
            label { display: block; font-weight: 600; font-size: 14px; margin-bottom: 6px; color: #374151; }
            textarea, select, input[type="file"] {
                width: 100%; padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px;
            }
            textarea { min-height: 120px; resize: vertical; }
            select { min-height: 42px; }
            .file-hint { font-size: 12px; color: #64748b; margin-top: 4px; }
            button.submit {
                width: 100%; padding: 12px; background: #2563eb; color: #fff; border: none; border-radius: 8px;
                font-size: 16px; font-weight: 600; cursor: pointer; margin-top: 12px;
            }
            button.submit:hover { background: #1d4ed8; }
            button.submit:disabled { opacity: 0.6; cursor: not-allowed; }
            .result-area { margin-top: 8px; }
            .result-answer { font-size: 16px; line-height: 1.6; white-space: pre-wrap; margin: 0 0 16px; padding: 16px; background: #eff6ff; border-left: 4px solid #2563eb; border-radius: 8px; }
            .meta { display: flex; gap: 16px; margin-bottom: 16px; font-size: 13px; color: #64748b; }
            .meta-item { background: #f1f5f9; padding: 6px 12px; border-radius: 6px; }
            h3 { font-size: 16px; margin: 20px 0 8px; color: #374151; }
            ul { margin: 0 0 16px; padding-left: 20px; }
            li { margin-bottom: 4px; color: #475569; }
            .clause { background: #fbfef5; border-left: 3px solid #15803d; padding: 8px 12px; border-radius: 6px; margin-bottom: 8px; font-size: 14px; }
            .error { color: #dc2626; background: #fef2f2; padding: 12px; border-radius: 8px; border: 1px solid #fecaca; }
            .loading { color: #64748b; font-style: italic; }
        </style>
    </head>
    <body>
        <header>
            <h1>Intelligent Query System</h1>
            <p class="subtitle">Ask questions about your insurance and legal documents</p>
        </header>

        <div class="card">
            <form id="queryForm">
                <label for="query">Your Question</label>
                <textarea id="query" name="query" placeholder="e.g., What is covered under my knee surgery policy?" required></textarea>

                <label for="doc_type">Document Type</label>
                <select id="doc_type" name="doc_type">
                    <option value="insurance">Insurance</option>
                    <option value="legal">Legal</option>
                </select>

                <label for="files">Upload Documents (PDF / DOCX / EML / TXT)</label>
                <input type="file" id="files" name="files" multiple accept=".pdf,.docx,.eml,.txt" />
                <p class="file-hint">Optional — documents are also loaded from the data/ folder automatically.</p>

                <button type="submit" id="submitBtn">Ask Question</button>
            </form>
        </div>

        <div class="result-area" id="resultArea" style="display:none;">
            <div class="result-answer" id="answer"></div>
            <div class="meta">
                <span class="meta-item"><b>Confidence:</b> <span id="confidence">—</span></span>
                <span class="meta-item"><b>Document Type:</b> <span id="docType">—</span></span>
            </div>
            <h3>Sources</h3>
            <ul id="sources"></ul>
            <h3>Extracted Clauses</h3>
            <div id="clauses"></div>
            <div class="error" id="error" style="display:none;"></div>
        </div>

        <script>
            const form = document.getElementById('queryForm');
            const resultArea = document.getElementById('resultArea');
            const answerEl = document.getElementById('answer');
            const confidenceEl = document.getElementById('confidence');
            const docTypeEl = document.getElementById('docType');
            const sourcesEl = document.getElementById('sources');
            const clausesEl = document.getElementById('clauses');
            const errorEl = document.getElementById('error');
            const submitBtn = document.getElementById('submitBtn');

            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                resultArea.style.display = 'none';
                errorEl.style.display = 'none';
                errorEl.textContent = '';
                submitBtn.disabled = true;
                submitBtn.textContent = 'Processing…';

                const query = document.getElementById('query').value;
                const docType = document.getElementById('doc_type').value;
                const files = document.getElementById('files').files;

                const formData = new FormData();
                formData.append('query', query);
                formData.append('doc_type', docType);
                for (let i = 0; i < files.length; i++) {
                    formData.append('files', files[i]);
                }

                try {
                    const response = await fetch('/query', { method: 'POST', body: formData });
                    if (!response.ok) {
                        throw new Error('Server error (' + response.status + ')');
                    }
                    const data = await response.json();

                    answerEl.textContent = data.answer || 'No answer returned.';
                    confidenceEl.textContent = (data.confidence * 100).toFixed(0) + '%';
                    docTypeEl.textContent = data.document_type || '—';

                    sourcesEl.innerHTML = '';
                    (data.sources || []).forEach(src => {
                        const li = document.createElement('li');
                        li.textContent = src;
                        sourcesEl.appendChild(li);
                    });
                    if (!(data.sources || []).length) {
                        sourcesEl.innerHTML = '<li><i>None</i></li>';
                    }

                    clausesEl.innerHTML = '';
                    (data.clauses || []).forEach(clause => {
                        const div = document.createElement('div');
                        div.className = 'clause';
                        div.textContent = clause;
                        clausesEl.appendChild(div);
                    });
                    if (!(data.clauses || []).length) {
                        clausesEl.innerHTML = '<div class="clause"><i>No clauses extracted.</i></div>';
                    }

                    resultArea.style.display = 'block';
                } catch (err) {
                    errorEl.textContent = 'Error: ' + err.message;
                    errorEl.style.display = 'block';
                } finally {
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Ask Question';
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/query")
async def query_endpoint(
    query: str = Form(...),
    doc_type: str = Form("insurance"),
    files: list[UploadFile] | None = None,
):
    """Handle user queries and document uploads."""
    try:
        doc_paths = []

        if files:
            # Save uploaded files to disk
            for uploaded_file in files:
                filename = uploaded_file.filename or "unnamed_file"
                file_path = UPLOAD_DIR / filename
                content = await uploaded_file.read()
                file_path.write_bytes(content)
                doc_paths.append(str(file_path))
        else:
            # Use existing documents in DATA_DIR
            doc_paths = [
                str(p)
                for p in Path(settings.DATA_DIR or "data").rglob("*")
                if p.suffix.lower() in [".pdf", ".docx", ".eml"]
            ]

        if doc_paths:
            logger.info(f"Loading {len(doc_paths)} documents...")
            iqs.load_documents(doc_paths)
        else:
            logger.warning("No documents found. Results may be incomplete.")

        result = iqs.query(query, document_type=doc_type)
        return JSONResponse(content=result.model_dump())
    except Exception as e:  # noqa: BLE001 — top-level API handler must return 500 for any unexpected error
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))
