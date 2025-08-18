
# Intelligent Query System

A modular system for processing documents (PDF/DOCX/Emails), generating embeddings, and answering natural language queries with structured outputs. Includes a Flask API and scripts for batch processing.

## Features
- PDF/DOCX/EML text extraction
- Paragraph-level splitting and cleaning
- SentenceTransformer embeddings with FAISS
- Clause extraction via regex for insurance/legal
- Query orchestration with confidence scoring
- Optional OpenAI LLM integration (fallback provided)
- REST API (`/api/query`, `/api/documents/upload`)
- Dockerized deployment

## Quickstart

### 1) Setup (local)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # then add your OPENAI_API_KEY if you want LLM responses
```

### 2) Index documents
Place documents in `data/documents/` (subfolders provided as examples).
Then run:
```bash
python scripts/setup_embeddings.py
```

### 3) Run CLI demo
```bash
python main.py --query "Does this policy cover knee surgery?" --doc-type insurance
```

### 4) Run API
```bash
export FLASK_APP=api/app.py
flask run -h 0.0.0.0 -p 8000
```

### 5) Docker
```bash
docker compose up --build
```

## Project Layout
See repository tree in the prompt; notable dirs:
- `src/core`: main logic (document processing, embeddings, clauses, query system)
- `src/utils`: helpers (logging, text processing, file utils)
- `src/models`: dataclasses / pydantic models
- `data`: sample hierarchy for your documents + persisted embeddings
- `api`: Flask app + routes
- `scripts`: batch utilities
- `tests`: lightweight sanity tests

## Notes
- FAISS uses inner-product with L2-normalized vectors for cosine similarity.
- OpenAI is optional; if `OPENAI_API_KEY` is absent, the system uses a pattern-matching fallback.
- PyPDF2 text extraction quality depends on the PDF; consider OCR for scans (not included).
