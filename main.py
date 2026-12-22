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
    """Serve a simple HTML UI for querying."""
    html_content = """
    <html>
    <head>
        <title>Intelligent Query System</title>
        <style>
            body { font-family: Arial; margin: 40px; }
            textarea, select { width: 100%; padding: 10px; margin: 10px 0; }
            button { padding: 10px 20px; font-size: 16px; }
            pre { background: #f4f4f4; padding: 15px; white-space: pre-wrap; }
        </style>
    </head>
    <body>
        <h1>Intelligent Query System</h1>
        <form id="queryForm">
            <label>Query:</label>
            <textarea id="query" rows="4" required></textarea>

            <label>Document Type:</label>
            <select id="doc_type">
                <option value="insurance">Insurance</option>
                <option value="legal">Legal</option>
            </select>

            <label>Upload Documents (PDF/DOCX/EML):</label>
            <input type="file" id="files" multiple />

            <button type="submit">Submit</button>
        </form>

        <h2>Result:</h2>
        <pre id="result"></pre>

        <script>
            const form = document.getElementById('queryForm');
            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                const query = document.getElementById('query').value;
                const doc_type = document.getElementById('doc_type').value;
                const filesInput = document.getElementById('files');
                const files = filesInput.files;

                const formData = new FormData();
                formData.append('query', query);
                formData.append('doc_type', doc_type);
                for (let i = 0; i < files.length; i++) {
                    formData.append('files', files[i]);
                }

                try {
                    const response = await fetch('/query', {
                        method: 'POST',
                        body: formData
                    });

                    if (!response.ok) {
                        throw new Error('Server error: ' + response.status);
                    }

                    const data = await response.json();
                    document.getElementById('result').textContent = JSON.stringify(data, null, 2);
                } catch (err) {
                    document.getElementById('result').textContent = 'Error: ' + err;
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
