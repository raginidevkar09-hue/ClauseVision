import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from backend.services.contract_store import save_analysis
from backend.services.risk_analyzer import RiskAnalyzer
from backend.services.clause_extractor import extract_clauses
from backend.graph.workflow import ContractAnalysisWorkflow

RISK_LEVEL_SCORES = {
    "LOW": 25,
    "MEDIUM": 50,
    "HIGH": 75,
    "CRITICAL": 90,
}


def _normalize_risk_level(level: Optional[str]) -> str:
    if not level:
        return "MEDIUM"
    return level.upper() if level.upper() in RISK_LEVEL_SCORES else "MEDIUM"


def _build_clause_response(clause: Dict[str, Any]) -> Dict[str, Any]:
    risk_level = _normalize_risk_level(clause.get("risk_level"))
    return {
        "id": str(uuid.uuid4()),
        "clause_type": clause.get("clause", "Unknown Clause"),
        "text": clause.get("text", ""),
        "risk_level": risk_level,
        "risk_score": RISK_LEVEL_SCORES[risk_level],
        "explanation": clause.get("risk_reason") or "",
    }


def _build_risk_items(assessment: Dict[str, Any], clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    risks: List[Dict[str, Any]] = []
    for violation in assessment.get("policy_violations", []):
        if not isinstance(violation, dict):
            continue

        risks.append({
            "id": str(uuid.uuid4()),
            "category": violation.get("policy", "Policy Compliance"),
            "severity": violation.get("severity", "MEDIUM"),
            "description": violation.get("issue", "Potential compliance violation"),
            "clause_reference": violation.get("clause", None),
            "recommendation": violation.get("issue") and f"Review: {violation.get('issue')}" or "Review the related policy compliance issue.",
        })

    for clause in clauses:
        if _normalize_risk_level(clause.get("risk_level")) in ["HIGH", "CRITICAL"]:
            risks.append({
                "id": str(uuid.uuid4()),
                "category": clause.get("clause", "High Risk Clause"),
                "severity": _normalize_risk_level(clause.get("risk_level")),
                "description": clause.get("risk_reason") or "High-risk clause detected.",
                "clause_reference": clause.get("clause"),
                "recommendation": "Review this clause with legal counsel.",
            })

    return risks


def _build_contract_metadata(filename: str, overall_risk: str, summary: str, contract_id: str) -> Dict[str, Any]:
    return {
        "id": contract_id,
        "filename": filename,
        "status": "analyzed",
        "created_at": datetime.utcnow().isoformat(),
        "overall_risk_score": RISK_LEVEL_SCORES.get(overall_risk, 50),
        "risk_level": overall_risk,
        "summary": summary,
    }


def _build_summary(assessment: Dict[str, Any], clauses: List[Dict[str, Any]], risks: List[Dict[str, Any]]) -> str:
    summary = [
        f"Extracted {len(clauses)} clauses.",
        f"Overall risk is {assessment.get('overall_risk', 'MEDIUM')}.",
    ]
    if risks:
        summary.append(f"Identified {len(risks)} risk items.")
    return " ".join(summary)


def build_analysis_response(result: Dict[str, Any], filename: str) -> Dict[str, Any]:
    contract_id = result.get("contract_id") or str(uuid.uuid4())
    risk_assessment = result.get("risk_assessment", {})
    clauses = [
        _build_clause_response(clause)
        for clause in risk_assessment.get("clauses", [])
        if isinstance(clause, dict)
    ]
    risks = _build_risk_items(risk_assessment, risk_assessment.get("clauses", []))
    overall_risk = _normalize_risk_level(risk_assessment.get("overall_risk"))
    summary = _build_summary(risk_assessment, clauses, risks)

    analysis = {
        "contract": _build_contract_metadata(filename, overall_risk, summary, contract_id),
        "clauses": clauses,
        "risks": risks,
        "overall_risk_score": RISK_LEVEL_SCORES[overall_risk],
        "summary": summary,
    }

    save_analysis(analysis)
    return analysis


def analyze_contract_text(contract_text: str, filename: Optional[str] = None, contract_id: Optional[str] = None) -> Dict[str, Any]:
    if not contract_id:
        contract_id = str(uuid.uuid4())[:8]
    if not filename:
        filename = "contract_text.txt"

    clauses = extract_clauses(contract_text)
    analyzer = RiskAnalyzer()
    risk_assessment = analyzer.analyze_contract_risks(contract_id, clauses)

    result = {
        "contract_id": contract_id,
        "risk_assessment": risk_assessment.dict() if hasattr(risk_assessment, "dict") else risk_assessment,
    }
    return build_analysis_response(result, filename)


def analyze_contract_file_path(file_path: str, contract_id: Optional[str] = None) -> Dict[str, Any]:
    if not contract_id:
        contract_id = str(uuid.uuid4())[:8]

    workflow = ContractAnalysisWorkflow()
    result = workflow.analyze_contract(file_path=file_path, contract_id=contract_id)

    if not result.get("success"):
        error = result.get("errors", ["Analysis failed"])
        if isinstance(error, list):
            error = error[0] if error else "Analysis failed"
        raise ValueError(str(error))

    return build_analysis_response(result, os.path.basename(file_path))
