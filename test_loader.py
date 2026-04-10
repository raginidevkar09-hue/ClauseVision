from backend.services.document_loader import load_contract

file_path = "data/contracts/sample_contract.pdf"

text = load_contract(file_path)

print("----- CONTRACT TEXT START -----")
print(text[:1000])  
print("----- CONTRACT TEXT END -----")