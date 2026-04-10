import copy
import os
import uuid
from typing import Any, Dict

from backend.services.clause_extractor import extract_clauses
from backend.services.document_loader import load_contract
from backend.services.risk_analyzer import RiskAnalyzer

INITIAL_WORKFLOW_STATE = {
    "contract_id": "",
    "file_path": "",
    "contract_text": "",
    "clauses": [],
    "risk_assessment": None,
    "errors": [],
    "status": "initialized",
}


def load_document_node(state: Dict[str, Any]) -> Dict[str, Any]:
    try:
        if not os.path.exists(state.get("file_path", "")):
            state.setdefault("errors", []).append(f"Contract file not found: {state.get('file_path', '')}")
            state["status"] = "failed"
            return state

        state["contract_text"] = load_contract(state["file_path"])
        state["status"] = "document_loaded"
        return state
    except Exception as error:
        state.setdefault("errors", []).append(f"Error loading document: {error}")
        state["status"] = "failed"
        return state


def extract_clauses_node(state: Dict[str, Any]) -> Dict[str, Any]:
    try:
        if not state.get("contract_text"):
            state.setdefault("errors", []).append("No contract text available for clause extraction")
            state["status"] = "failed"
            return state

        state["clauses"] = extract_clauses(state["contract_text"])
        state["status"] = "clauses_extracted"
        return state
    except Exception as error:
        state.setdefault("errors", []).append(f"Error extracting clauses: {error}")
        state["status"] = "failed"
        return state


def analyze_risks_node(state: Dict[str, Any]) -> Dict[str, Any]:
    try:
        analyzer = RiskAnalyzer()
        state["risk_assessment"] = analyzer.analyze_contract_risks(
            state.get("contract_id", ""),
            state.get("clauses", []),
        )
        state["status"] = "analysis_complete"
        return state
    except Exception as error:
        state.setdefault("errors", []).append(f"Error analyzing risks: {error}")
        state["status"] = "failed"
        return state


def validate_input_node(state: Dict[str, Any]) -> Dict[str, Any]:
    if not state.get("file_path"):
        state.setdefault("errors", []).append("File path is required")
        state["status"] = "failed"
        return state

    if not state.get("contract_id"):
        state["contract_id"] = str(uuid.uuid4())[:8]

    state["status"] = "validated"
    return state


class ContractAnalysisWorkflow:
    """Sequential workflow for contract analysis."""

    def analyze_contract(self, file_path: str, contract_id: str = None) -> Dict[str, Any]:
        state = copy.deepcopy(INITIAL_WORKFLOW_STATE)
        state["file_path"] = file_path
        state["contract_id"] = contract_id or ""

        for step in (validate_input_node, load_document_node, extract_clauses_node, analyze_risks_node):
            state = step(state)
            if state.get("status") == "failed":
                break

        if state.get("status") == "analysis_complete" and state.get("risk_assessment"):
            risk_assessment = state["risk_assessment"]
            if hasattr(risk_assessment, "dict"):
                risk_assessment = risk_assessment.dict()
            return {
                "success": True,
                "contract_id": state.get("contract_id"),
                "risk_assessment": risk_assessment,
                "status": "completed",
            }

        return {
            "success": False,
            "errors": state.get("errors", []),
            "status": state.get("status", "failed"),
        }
