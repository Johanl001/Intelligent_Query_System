"""Core query system: document ingestion, embedding, retrieval, and answering."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class QueryResult(BaseModel):
    """Structured response to a user query."""

    answer: str
    confidence: float
    document_type: str
    sources: list[str] = field(default_factory=list)
    clauses: list[str] = field(default_factory=list)


@dataclass
class DocumentChunk:
    """A paragraph-sized chunk of text extracted from a document."""

    text: str
    source: str
    chunk_index: int


class IntelligentQuerySystem:
    """Ingest documents, build a FAISS index, and answer natural-language queries.

    Parameters
    ----------
    openai_api_key:
        Optional OpenAI API key. When absent, the system falls back to
        pattern-matching clause extraction and retrieval-based answers.
    """

    def __init__(self, openai_api_key: str | None = None) -> None:
        self.openai_api_key = openai_api_key
        self._chunks: list[DocumentChunk] = []
        self._index: Any = None  # faiss.IndexFlatIP, populated lazily
        self._embedding_model: Any = None  # SentenceTransformer, populated lazily
        self._initialized = False
        logger.info(
            "IntelligentQuerySystem initialized (openai_key=%s)",
            "set" if openai_api_key else "not set",
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load_documents(self, doc_paths: list[str]) -> None:
        """Load, parse, and index documents from the given file paths."""
        if not doc_paths:
            logger.warning("No document paths provided to load_documents")
            self._initialized = True
            return

        raw_texts: list[tuple[str, str]] = []  # (text, source)
        for path_str in doc_paths:
            path = Path(path_str)
            if not path.exists():
                logger.warning("Document not found: %s", path_str)
                continue
            text = self._extract_text(path)
            if text.strip():
                raw_texts.append((text, str(path)))
            else:
                logger.warning("No extractable text in %s", path_str)

        if not raw_texts:
            logger.warning("No document text extracted; index will be empty")
            self._initialized = True
            return

        chunks = self._split_into_chunks(raw_texts)
        self._chunks = chunks
        self._build_index(chunks)
        self._initialized = True
        logger.info(
            "Indexed %d chunks from %d documents", len(chunks), len(raw_texts)
        )

    def query(self, query: str, document_type: str = "insurance") -> QueryResult:
        """Answer a natural-language query against the indexed documents.

        Returns a QueryResult with an answer, confidence score, source
        documents, and any extracted clauses.
        """
        if not self._initialized or not self._chunks:
            return QueryResult(
                answer="No documents have been indexed. Please upload documents first.",
                confidence=0.0,
                document_type=document_type,
            )

        if not query or not query.strip():
            return QueryResult(
                answer="Empty query.",
                confidence=0.0,
                document_type=document_type,
            )

        # Retrieve top-k relevant chunks
        top_chunks = self._retrieve(query, top_k=5)

        # Extract clauses relevant to the document type
        clauses = self._extract_clauses(query, document_type)

        # Build answer
        if self.openai_api_key:
            answer = self._answer_with_llm(query, top_chunks, document_type)
            confidence = 0.85
        else:
            answer = self._answer_from_chunks(query, top_chunks, document_type)
            confidence = 0.6 if top_chunks else 0.2

        sources = list(dict.fromkeys(c.source for c in top_chunks))

        return QueryResult(
            answer=answer,
            confidence=confidence,
            document_type=document_type,
            sources=sources,
            clauses=clauses,
        )

    # ------------------------------------------------------------------
    # Internal: text extraction
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_text(path: Path) -> str:
        """Extract text from a PDF, DOCX, or EML file."""
        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                return IntelligentQuerySystem._extract_pdf(path)
            if suffix == ".docx":
                return IntelligentQuerySystem._extract_docx(path)
            if suffix == ".eml":
                return IntelligentQuerySystem._extract_eml(path)
            # Fallback: try reading as plain text
            return path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to extract text from %s: %s", path, exc)
            return ""

    @staticmethod
    def _extract_pdf(path: Path) -> str:
        try:
            import PyPDF2

            reader = PyPDF2.PdfReader(str(path))
            return "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
        except ImportError:
            logger.warning("PyPDF2 not installed; cannot parse PDF: %s", path)
            return ""

    @staticmethod
    def _extract_docx(path: Path) -> str:
        try:
            import docx

            doc = docx.Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        except ImportError:
            logger.warning("python-docx not installed; cannot parse DOCX: %s", path)
            return ""

    @staticmethod
    def _extract_eml(path: Path) -> str:
        try:
            from email import policy
            from email.parser import BytesParser

            with open(path, "rb") as f:
                msg = BytesParser(policy=policy.default).parse(f)
            parts = []
            body = msg.get_body(preferencelist=("plain", "html"))
            if body is not None:
                parts.append(body.get_content())
            else:
                payload = msg.get_payload(decode=True)
                if isinstance(payload, bytes):
                    parts.append(payload.decode("utf-8", errors="ignore"))
                elif payload is not None:
                    parts.append(str(payload))
                else:
                    parts.append("")
            return "\n".join(parts)
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to parse EML %s: %s", path, exc)
            return ""

    # ------------------------------------------------------------------
    # Internal: chunking
    # ------------------------------------------------------------------

    @staticmethod
    def _split_into_chunks(
        raw_texts: list[tuple[str, str]],
        max_chars: int = 1000,
    ) -> list[DocumentChunk]:
        """Split raw texts into paragraph-sized chunks."""
        chunks: list[DocumentChunk] = []
        for text, source in raw_texts:
            paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
            for para in paragraphs:
                if len(para) > max_chars:
                    # Split long paragraphs on sentence boundaries
                    sentences = re.split(r"(?<=[.!?])\s+", para)
                    current = ""
                    for sentence in sentences:
                        if len(current) + len(sentence) > max_chars and current:
                            chunks.append(
                                DocumentChunk(
                                    text=current.strip(),
                                    source=source,
                                    chunk_index=len(chunks),
                                )
                            )
                            current = sentence
                        else:
                            current = (current + " " + sentence).strip()
                    if current.strip():
                        chunks.append(
                            DocumentChunk(
                                text=current.strip(),
                                source=source,
                                chunk_index=len(chunks),
                            )
                        )
                else:
                    chunks.append(
                        DocumentChunk(
                            text=para,
                            source=source,
                            chunk_index=len(chunks),
                        )
                    )
        return chunks

    # ------------------------------------------------------------------
    # Internal: embedding + FAISS index
    # ------------------------------------------------------------------

    def _ensure_embedding_model(self) -> Any:
        """Lazily load the sentence-transformers model."""
        if self._embedding_model is None:
            from sentence_transformers import SentenceTransformer

            model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
            logger.info("Loading embedding model: %s", model_name)
            self._embedding_model = SentenceTransformer(model_name)
        return self._embedding_model

    def _build_index(self, chunks: list[DocumentChunk]) -> None:
        """Build a FAISS index over chunk embeddings."""
        try:
            import faiss
            import numpy as np

            model = self._ensure_embedding_model()
            texts = [c.text for c in chunks]
            embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            embeddings = embeddings.astype("float32")
            # L2-normalize for cosine similarity via inner product
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            embeddings = embeddings / norms

            dimension = embeddings.shape[1]
            self._index = faiss.IndexFlatIP(dimension)
            self._index.add(embeddings)
            logger.info("FAISS index built with %d vectors", dimension)
        except ImportError:
            logger.warning(
                "faiss-cpu or sentence-transformers not installed; "
                "semantic search unavailable, falling back to keyword matching"
            )
            self._index = None
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to build FAISS index: %s", exc)
            self._index = None

    def _retrieve(self, query: str, top_k: int = 5) -> list[DocumentChunk]:
        """Retrieve the top-k most relevant chunks for a query."""
        if not self._chunks:
            return []

        if self._index is not None and self._embedding_model is not None:
            return self._semantic_retrieve(query, top_k)
        return self._keyword_retrieve(query, top_k)

    def _semantic_retrieve(self, query: str, top_k: int) -> list[DocumentChunk]:
        import numpy as np

        model = self._ensure_embedding_model()
        q_emb = model.encode([query], convert_to_numpy=True).astype("float32")
        norm = np.linalg.norm(q_emb)
        if norm > 0:
            q_emb = q_emb / norm

        scores, indices = self._index.search(q_emb, min(top_k, len(self._chunks)))
        results: list[DocumentChunk] = []
        for score, idx in zip(scores[0], indices[0]):
            # Cosine similarity threshold: skip results that are not semantically relevant
            if score < 0.3:
                continue
            if 0 <= idx < len(self._chunks):
                results.append(self._chunks[idx])
        return results

    def _keyword_retrieve(self, query: str, top_k: int) -> list[DocumentChunk]:
        """Fallback keyword-based retrieval when FAISS is unavailable."""
        query_terms = set(query.lower().split())
        scored: list[tuple[float, DocumentChunk]] = []
        for chunk in self._chunks:
            chunk_terms = set(chunk.text.lower().split())
            overlap = len(query_terms & chunk_terms)
            if overlap > 0:
                scored.append((overlap, chunk))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [chunk for _, chunk in scored[:top_k]]

    # ------------------------------------------------------------------
    # Internal: clause extraction
    # ------------------------------------------------------------------

    def _extract_clauses(self, query: str, document_type: str) -> list[str]:
        """Extract relevant clauses using regex patterns for insurance/legal docs."""
        if not self._chunks:
            return []

        patterns: dict[str, list[re.Pattern[str]]] = {
            "insurance": [
                re.compile(r"(?:coverage|covers|covered|benefit|claim|exclusion|deductible|premium)[^.]*\.", re.IGNORECASE),
                re.compile(r"(?:knee|surgery|hospital|treatment|procedure)[^.]*\.", re.IGNORECASE),
            ],
            "legal": [
                re.compile(r"(?:shall|must|may not|agreement|contract|party|liability|indemnif)[^.]*\.", re.IGNORECASE),
                re.compile(r"(?:terminat|breach|waiver|governing law|jurisdiction)[^.]*\.", re.IGNORECASE),
            ],
        }

        doc_patterns = patterns.get(document_type, patterns["insurance"])
        found: list[str] = []
        seen = set()
        for chunk in self._chunks:
            for pattern in doc_patterns:
                for match in pattern.finditer(chunk.text):
                    clause = match.group(0).strip()
                    if clause and clause not in seen:
                        seen.add(clause)
                        found.append(clause)
        return found[:10]

    # ------------------------------------------------------------------
    # Internal: answer generation
    # ------------------------------------------------------------------

    def _answer_with_llm(
        self, query: str, chunks: list[DocumentChunk], document_type: str
    ) -> str:
        """Use OpenAI to generate an answer from retrieved chunks."""
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.openai_api_key)
            context = "\n\n".join(f"[{c.source}] {c.text}" for c in chunks)
            system_prompt = (
                f"You are an assistant answering questions about {document_type} documents. "
                "Answer using only the provided context. If the answer is not in the context, "
                "say so. Be concise and cite sources."
            )
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion: {query}",
                    },
                ],
                temperature=0.2,
                max_tokens=500,
            )
            return response.choices[0].message.content or "No answer generated."
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI answer failed: %s", exc)
            return self._answer_from_chunks(query, chunks, document_type)

    @staticmethod
    def _answer_from_chunks(
        query: str, chunks: list[DocumentChunk], document_type: str
    ) -> str:
        """Build an extractive answer from retrieved chunks without an LLM."""
        if not chunks:
            return (
                "No relevant documents found for your query. "
                "Try uploading documents related to your question."
            )

        # Simple extractive answer: return the most relevant chunk text
        best = chunks[0]
        answer = best.text[:500]
        if len(best.text) > 500:
            answer += "..."
        return answer
