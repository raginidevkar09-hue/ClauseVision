import requests
from pathlib import Path

file_path = Path('..').resolve() / 'data' / 'contracts' / 'sample_contract.txt'
if not file_path.exists():
    file_path = Path('..').resolve() / 'data' / 'contracts' / 'sample_contract.pdf'
print('Using file:', file_path)
with open(file_path, 'rb') as f:
    response = requests.post('http://127.0.0.1:8000/analyze/upload', files={'file': (file_path.name, f)})
    print('status', response.status_code)
    print('content-type', response.headers.get('content-type'))
    print(response.text)
