import os


def load_contract(file_path: str) -> str:
    """Read a PDF or text contract and return the extracted text."""

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Contract file not found: {file_path}")

    file_extension = os.path.splitext(file_path)[1].lower()

    if file_extension == ".pdf":
        return _load_pdf_contract(file_path)
    if file_extension == ".txt":
        return _load_text_contract(file_path)
    raise ValueError(f"Unsupported file type: {file_extension}. Only .pdf and .txt files are supported.")


def _load_pdf_contract(file_path: str) -> str:
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    text_parts = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)

    return "\n".join(text_parts)


def _load_text_contract(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()
