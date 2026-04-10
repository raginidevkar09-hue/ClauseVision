from backend.services.document_loader import load_contract
from backend.services.clause_extractor import extract_clauses

file_path = "data/contracts/sample_contract.pdf"

text = load_contract(file_path)

clauses = extract_clauses(text)

print("Extracted Clauses:\n")
print(clauses)