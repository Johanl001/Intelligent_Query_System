---
title: Intelligent Query System
emoji: 🔍
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
---

# Intelligent Query System

A FastAPI-based document Q&A system. Upload PDF/DOCX/EML/TXT documents, ask natural-language questions, and get structured answers with confidence scores, sources, and extracted clauses.

Works without an OpenAI API key (pattern-matching fallback included).

## Features

- PDF/DOCX/EML/TXT text extraction
- SentenceTransformer embeddings + FAISS semantic search
- Cosine-similarity threshold filtering for relevant results
- Regex-based clause extraction (insurance/legal)
- Confidence scoring on every answer
- REST API at `/query`
- Browser UI at `/`
- Dockerized for one-command deployment

## Quickstart (local)

```powershell
# 1) Install dependencies
pip install -r requirements.txt

# 2) Add test documents (already present in data/documents/test/)
#    Or drop your own PDF/DOCX/EML/TXT files into data/

# 3) Run the server
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# 4) Open the UI
#    http://127.0.0.1:8000
```

Optional: copy `.env.example` to `.env` and set `OPENAI_API_KEY` for LLM-generated answers. Without it, the system uses a pattern-matching fallback.

## Test with curl (real example)

The `data/documents/test/sample_policy.txt` contains:

> This policy covers knee surgery for all members. The deductible is 00 and the premium is 00 per month. Exclusions include cosmetic procedures and pre-existing conditions.

### 1) Ask a question (no file upload — uses docs in `data/`)

```powershell
curl -X POST http://127.0.0.1:8000/query `
  -F "query=knee surgery" `
  -F "doc_type=insurance"
```

Example response:

```json
{
  "answer": "This policy covers knee surgery for all members. The deductible is 00 and the premium is 00 per month.",
  "confidence": 0.85,
  "document_type": "insurance",
  "sources": ["data/documents/test/sample_policy.txt"],
  "clauses": [
    "This policy covers knee surgery for all members.",
    "Exclusions include cosmetic procedures and pre-existing conditions."
  ]
}
```

### 2) Upload a document with your query

```powershell
curl -X POST http://127.0.0.1:8000/query `
  -F "query=deductible" `
  -F "doc_type=insurance" `
  -F "files=@data/documents/test/sample_policy.txt"
```

### 3) Legal document type

```powershell
curl -X POST http://127.0.0.1:8000/query `
  -F "query=termination" `
  -F "doc_type=legal"
```

### 4) Browser UI

Visit http://127.0.0.1:8000 — fill in your question, optionally upload files, and submit.

## Run tests

```powershell
pip install pytest
python -m pytest tests/ -v
```

16 tests pass covering document loading, querying, clause extraction, and the QueryResult model.

## Docker deployment

### Build and run locally

```powershell
docker build -t intelligent-query-system .
docker run -p 8000:8000 intelligent-query-system
```

Then open http://localhost:8000.

### With docker-compose

```powershell
docker compose up --build
```

### With OpenAI API key (optional)

```powershell
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-your-key intelligent-query-system
```

Or add it to a `.env` file and use `docker compose --env-file .env up`.

## Project layout

```
main.py              # FastAPI app + /query endpoint + browser UI
wsgi.py              # WSGI entry point for gunicorn
config.py            # Settings (env-backed, no hardcoded secrets)
src/core/query_system.py   # Document loading, embeddings, FAISS, Q&A
src/utils/logging_config.py # Logging setup
src/__init__.py      # Package marker
tests/               # Pytest suite (16 tests)
requirements.txt     # Python dependencies
mypy.ini             # Type-checking config
.env.example         # Environment variable template
```

## Notes

- FAISS uses inner-product with L2-normalized vectors (cosine similarity).
- Results below a 0.3 cosine-similarity threshold are filtered out.
- OpenAI is optional; absence falls back to pattern-matching answers.
- `API_SECRET` defaults to `None` — set it in production for authentication.
