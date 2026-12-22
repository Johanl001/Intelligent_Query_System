"""Quick pipeline test."""
from src.core.query_system import IntelligentQuerySystem

iqs = IntelligentQuerySystem()
iqs.load_documents(["data/documents/test/sample_policy.txt"])
result = iqs.query("Does this policy cover knee surgery?", document_type="insurance")
print("Answer:", result.answer)
print("Confidence:", result.confidence)
print("Sources:", result.sources)
print("Clauses:", result.clauses)
