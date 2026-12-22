"""Unit tests for the Intelligent Query System."""

import tempfile
from pathlib import Path

from src.core.query_system import (
    DocumentChunk,
    IntelligentQuerySystem,
    QueryResult,
)


class TestQueryResult:
    """Tests for the QueryResult pydantic model."""

    def test_default_values(self):
        result = QueryResult(answer="test", confidence=0.5, document_type="insurance")
        assert result.answer == "test"
        assert result.confidence == 0.5
        assert result.document_type == "insurance"
        assert result.sources == []
        assert result.clauses == []

    def test_model_dump(self):
        result = QueryResult(
            answer="yes",
            confidence=0.9,
            document_type="legal",
            sources=["doc1.txt"],
            clauses=["clause one"],
        )
        dumped = result.model_dump()
        assert dumped["answer"] == "yes"
        assert dumped["confidence"] == 0.9
        assert dumped["document_type"] == "legal"
        assert dumped["sources"] == ["doc1.txt"]
        assert dumped["clauses"] == ["clause one"]


class TestIntelligentQuerySystemInit:
    """Tests for IntelligentQuerySystem construction."""

    def test_init_without_api_key(self):
        iqs = IntelligentQuerySystem()
        assert iqs.openai_api_key is None
        assert not iqs._initialized

    def test_init_with_api_key(self):
        iqs = IntelligentQuerySystem(openai_api_key="test-key")
        assert iqs.openai_api_key == "test-key"

    def test_query_before_load_returns_empty(self):
        iqs = IntelligentQuerySystem()
        result = iqs.query("anything", document_type="insurance")
        assert result.confidence == 0.0
        assert "No documents have been indexed" in result.answer


class TestDocumentLoading:
    """Tests for document loading and indexing."""

    def test_load_empty_paths(self):
        iqs = IntelligentQuerySystem()
        iqs.load_documents([])
        assert iqs._initialized
        assert iqs._chunks == []

    def test_load_nonexistent_file(self):
        iqs = IntelligentQuerySystem()
        iqs.load_documents(["/nonexistent/path.txt"])
        assert iqs._initialized
        assert iqs._chunks == []

    def test_load_text_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text("Hello world. This is a test document about insurance coverage.")
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            assert len(iqs._chunks) > 0
            assert any("insurance" in c.text.lower() for c in iqs._chunks)

    def test_load_multiple_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc1 = Path(tmpdir) / "a.txt"
            doc1.write_text("Document A covers knee surgery.")
            doc2 = Path(tmpdir) / "b.txt"
            doc2.write_text("Document B covers dental procedures.")
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc1), str(doc2)])
            assert len(iqs._chunks) >= 2


class TestQuery:
    """Tests for query answering."""

    def test_empty_query(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text("Some content about insurance.")
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            result = iqs.query("", document_type="insurance")
            assert result.confidence == 0.0

    def test_query_with_keyword_match(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text("This policy covers knee surgery for all members.")
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            result = iqs.query("knee surgery", document_type="insurance")
            assert result.confidence > 0
            assert len(result.sources) > 0
            assert "knee" in result.answer.lower() or "surgery" in result.answer.lower()

    def test_query_no_match(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text("This policy covers dental procedures only.")
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            result = iqs.query("knee surgery", document_type="insurance")
            # Keyword retrieval should find nothing relevant
            assert result.confidence == 0.2 or "No relevant documents" in result.answer


class TestClauseExtraction:
    """Tests for regex-based clause extraction."""

    def test_insurance_clauses(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text(
                "This policy covers knee surgery. "
                "The deductible is $500. "
                "Exclusions include cosmetic procedures."
            )
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            clauses = iqs._extract_clauses("knee surgery", "insurance")
            assert len(clauses) > 0

    def test_legal_clauses(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            doc = Path(tmpdir) / "test.txt"
            doc.write_text(
                "This agreement shall terminate upon breach. "
                "The parties agree to governing law of California."
            )
            iqs = IntelligentQuerySystem()
            iqs.load_documents([str(doc)])
            clauses = iqs._extract_clauses("termination", "legal")
            assert len(clauses) > 0

    def test_no_clauses_without_documents(self):
        iqs = IntelligentQuerySystem()
        clauses = iqs._extract_clauses("anything", "insurance")
        assert clauses == []


class TestDocumentChunk:
    """Tests for DocumentChunk dataclass."""

    def test_chunk_creation(self):
        chunk = DocumentChunk(text="hello", source="test.txt", chunk_index=0)
        assert chunk.text == "hello"
        assert chunk.source == "test.txt"
        assert chunk.chunk_index == 0
