import re
from typing import List

from backend.models import Clause

CLAUSE_PATTERNS = [
    ("Payment Terms", ("payment", "invoice", "late payment", "fees")),
    ("Termination", ("termination", "terminate", "notice period")),
    ("Liability and Indemnification", ("liability", "indemn", "damages")),
    ("Intellectual Property", ("intellectual property", "deliverables", "license", "copyright")),
    ("Confidentiality", ("confidential", "non-disclosure", "nda")),
    ("Force Majeure", ("force majeure", "acts of god", "events beyond")),
    ("Governing Law", ("governing law", "jurisdiction", "dispute resolution")),
    ("Data Protection", ("data protection", "privacy", "gdpr", "ccpa", "security measures")),
    ("Warranty", ("warranty", "warranties", "service levels")),
    ("Insurance", ("insurance", "insured")),
]


def _normalize_text(contract_text: str) -> str:
    return re.sub(r"\r\n?", "\n", contract_text or "").strip()


def _clean_block(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _split_into_sections(contract_text: str) -> List[Clause]:
    pattern = re.compile(r"(?m)^(?P<header>[A-Z][A-Z &/()-]{2,}):\s*$")
    matches = list(pattern.finditer(contract_text))
    if not matches:
        return []

    clauses: List[Clause] = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(contract_text)
        header = match.group("header").strip().title()
        body = _clean_block(contract_text[start:end])
        if body:
            clauses.append(Clause(clause=header, text=body))
    return clauses


def _classify_paragraphs(contract_text: str) -> List[Clause]:
    clauses: List[Clause] = []
    paragraphs = [
        _clean_block(paragraph)
        for paragraph in re.split(r"\n\s*\n", contract_text)
        if _clean_block(paragraph)
    ]

    for paragraph in paragraphs:
        lowered = paragraph.lower()
        for clause_name, keywords in CLAUSE_PATTERNS:
            if any(keyword in lowered for keyword in keywords):
                clauses.append(Clause(clause=clause_name, text=paragraph))
                break

    return clauses


def _normalize_clause_name(clause_name: str) -> str:
    lowered = clause_name.lower()
    for canonical_name, keywords in CLAUSE_PATTERNS:
        if canonical_name.lower() in lowered or any(keyword in lowered for keyword in keywords):
            return canonical_name
    return clause_name.strip()


def _dedupe_clauses(clauses: List[Clause]) -> List[Clause]:
    deduped: List[Clause] = []
    seen = set()

    for clause in clauses:
        normalized_name = _normalize_clause_name(clause.clause)
        normalized_text = _clean_block(clause.text)
        key = (normalized_name.lower(), normalized_text.lower())
        if not normalized_text or key in seen:
            continue
        seen.add(key)
        deduped.append(Clause(clause=normalized_name, text=normalized_text))

    return deduped


def extract_clauses(contract_text: str) -> List[Clause]:
    """Extract important legal clauses using lightweight local heuristics."""

    normalized_text = _normalize_text(contract_text)
    if not normalized_text:
        return []

    section_clauses = _split_into_sections(normalized_text)
    if section_clauses:
        return _dedupe_clauses(section_clauses)

    return _dedupe_clauses(_classify_paragraphs(normalized_text))
