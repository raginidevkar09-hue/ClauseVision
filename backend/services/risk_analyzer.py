from typing import Any, Dict, List

from backend.models import Clause, RiskAssessment
from backend.services.rag_pipeline import RAGPipeline

SEVERITY_ORDER = {
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


class RiskAnalyzer:
    def __init__(self):
        self.rag_pipeline = RAGPipeline()

    def analyze_contract_risks(self, contract_id: str, clauses: List[Clause]) -> RiskAssessment:
        analyzed_clauses: List[Clause] = []
        policy_violations: List[Dict[str, Any]] = []

        for clause in clauses:
            clause_dict = {
                "clause": clause.clause,
                "text": clause.text,
            }
            comparison = self.rag_pipeline.compare_clause_with_policies(clause_dict)
            risk = self._assess_clause_risk(clause_dict, comparison)

            clause.risk_level = risk["risk_level"]
            clause.risk_reason = risk["reason"]
            analyzed_clauses.append(clause)

            if not comparison["comparison"]["compliant"]:
                policy_violations.extend(comparison["comparison"]["issues"])

        overall_risk = self._calculate_overall_risk(analyzed_clauses, policy_violations)
        recommendations = self._generate_recommendations(analyzed_clauses, policy_violations)

        return RiskAssessment(
            contract_id=contract_id,
            overall_risk=overall_risk,
            clauses=analyzed_clauses,
            policy_violations=policy_violations,
            recommendations=recommendations,
        )

    def _assess_clause_risk(self, clause: Dict[str, str], comparison: Dict[str, Any]) -> Dict[str, str]:
        issues = comparison.get("comparison", {}).get("issues", [])
        clause_text = clause["text"].lower()
        clause_type = clause["clause"].lower()

        if issues:
            highest = max(SEVERITY_ORDER.get(issue.get("severity", "MEDIUM"), 2) for issue in issues)
            risk_level = next(level for level, score in SEVERITY_ORDER.items() if score == highest)
            reason = issues[0].get("issue", "Policy compliance issue detected.")
            return {"risk_level": risk_level, "reason": reason}

        if "liability" in clause_type and "unlimited" in clause_text:
            return {"risk_level": "CRITICAL", "reason": "Unlimited liability language creates severe exposure."}
        if "termination" in clause_type and "immediate" in clause_text:
            return {"risk_level": "HIGH", "reason": "Immediate termination rights can create operational risk."}
        if "force majeure" in clause_type:
            return {"risk_level": "LOW", "reason": "Standard force majeure language presents limited risk."}

        return {"risk_level": "LOW", "reason": "Clause aligns with baseline policy expectations."}

    def _calculate_overall_risk(self, clauses: List[Clause], violations: List[Dict[str, Any]]) -> str:
        if not clauses:
            return "LOW"

        total = sum(SEVERITY_ORDER.get(clause.risk_level or "LOW", 1) for clause in clauses)
        average = total / len(clauses)
        average += min(len(violations) * 0.2, 1.0)

        if average >= 3.5:
            return "CRITICAL"
        if average >= 2.5:
            return "HIGH"
        if average >= 1.5:
            return "MEDIUM"
        return "LOW"

    def _generate_recommendations(self, clauses: List[Clause], violations: List[Dict[str, Any]]) -> List[str]:
        recommendations: List[str] = []
        high_risk_clauses = [clause for clause in clauses if clause.risk_level in {"HIGH", "CRITICAL"}]

        if high_risk_clauses:
            recommendations.append(f"Review {len(high_risk_clauses)} higher-risk clauses with legal counsel.")
        if violations:
            recommendations.append(f"Address {len(violations)} policy compliance issues before signature.")

        issue_text = " ".join(issue.get("issue", "") for issue in violations).lower()
        if "payment" in issue_text:
            recommendations.append("Negotiate payment terms to match the 30-day policy and penalty cap.")
        if "termination" in issue_text:
            recommendations.append("Extend termination notice to at least 30 days.")
        if "liability" in issue_text or "indemn" in issue_text:
            recommendations.append("Tie liability limits to contract value and make indemnification mutual.")
        if "data protection" in issue_text or "gdpr" in issue_text or "ccpa" in issue_text:
            recommendations.append("Add explicit GDPR, CCPA, and breach-notification language.")

        if not recommendations:
            recommendations.append("Contract appears to be within acceptable risk parameters.")

        recommendations.append("Schedule a periodic contract review if the agreement remains active long term.")
        return recommendations
