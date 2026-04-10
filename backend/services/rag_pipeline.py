import os
import re
from typing import Any, Dict, List

class RAGPipeline:
    def __init__(self):
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.policy_sections = self._load_policy_sections()

    def _policy_candidates(self) -> List[str]:
        return [
            os.path.join(self.project_root, "data", "policies.txt"),
            os.path.join(self.project_root, "backend", "data", "policies.txt"),
        ]

    def _load_policy_sections(self) -> List[Dict[str, str]]:
        for path in self._policy_candidates():
            if os.path.exists(path) and os.path.getsize(path) > 0:
                with open(path, "r", encoding="utf-8") as file:
                    content = file.read().strip()
                if content:
                    return self._split_policies_into_sections(content)

        return self._split_policies_into_sections(self._sample_policies())

    def _sample_policies(self) -> str:
        return """
# Payment Terms Policy
All contracts must include payment terms that require payment within 30 days of invoice date.
Late payment penalties must not exceed 1.5% per month.
Advance payments are required for contracts over $100,000.

# Termination Policy
Contracts must allow termination with 30 days written notice.
Termination fees must not exceed 10% of remaining contract value.
Force majeure clauses must be mutual and reasonable.

# Liability Policy
Company liability must be limited to the contract value.
Indemnification clauses must be mutual.
Warranties must be limited to 12 months.

# Data Protection Policy
All contracts must comply with GDPR and CCPA requirements.
Data processing agreements must be included for EU customers.
Breach notification requirements must be within 72 hours.

# Intellectual Property Policy
Company retains all IP rights to deliverables.
Client IP must be clearly identified and protected.
Open source licenses must be approved by legal department.
""".strip()

    def _split_policies_into_sections(self, content: str) -> List[Dict[str, str]]:
        sections: List[Dict[str, str]] = []
        current_title = "General Policy"
        current_content: List[str] = []

        for raw_line in content.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("#"):
                if current_content:
                    sections.append({
                        "title": current_title,
                        "content": " ".join(current_content),
                        "category": self._categorize_policy(current_title),
                    })
                current_title = line.lstrip("#").strip()
                current_content = []
            else:
                current_content.append(line)

        if current_content:
            sections.append({
                "title": current_title,
                "content": " ".join(current_content),
                "category": self._categorize_policy(current_title),
            })

        return sections

    def _categorize_policy(self, title: str) -> str:
        title_lower = title.lower()
        if "payment" in title_lower:
            return "financial"
        if "termination" in title_lower:
            return "contract_management"
        if "liability" in title_lower:
            return "risk_management"
        if "data" in title_lower or "privacy" in title_lower:
            return "compliance"
        if "intellectual" in title_lower or "ip" in title_lower:
            return "intellectual_property"
        return "general"

    def search_policies(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        query_terms = set(re.findall(r"[a-zA-Z]{3,}", query.lower()))
        scored_results: List[Dict[str, Any]] = []

        for section in self.policy_sections:
            haystack = f"{section['title']} {section['content']}".lower()
            section_terms = set(re.findall(r"[a-zA-Z]{3,}", haystack))
            overlap = len(query_terms & section_terms)
            if overlap == 0:
                continue
            scored_results.append({
                "content": section["content"],
                "metadata": {
                    "title": section["title"],
                    "category": section["category"],
                    "type": "policy",
                },
                "similarity_score": float(overlap),
            })

        scored_results.sort(key=lambda item: item["similarity_score"], reverse=True)
        return scored_results[:k]

    def compare_clause_with_policies(self, clause: Dict[str, str]) -> Dict[str, Any]:
        query = f"{clause['clause']} {clause['text'][:500]}"
        relevant_policies = self.search_policies(query, k=3)
        comparison = self._analyze_compliance(clause, relevant_policies)
        return {
            "clause": clause,
            "relevant_policies": relevant_policies,
            "comparison": comparison,
        }

    def _analyze_compliance(self, clause: Dict[str, str], policies: List[Dict[str, Any]]) -> Dict[str, Any]:
        compliance_issues: List[Dict[str, str]] = []
        clause_text = clause["text"].lower()
        clause_type = clause["clause"].lower()

        def add_issue(issue: str, policy: str, severity: str) -> None:
            if not any(existing["issue"] == issue for existing in compliance_issues):
                compliance_issues.append({
                    "issue": issue,
                    "policy": policy,
                    "severity": severity,
                    "clause": clause["clause"],
                })

        for policy in policies:
            title = policy["metadata"]["title"]
            if "payment" in clause_type:
                if "60 days" in clause_text or "45 days" in clause_text or "90 days" in clause_text:
                    add_issue("Payment window exceeds the 30-day policy.", title, "HIGH")
                if "2%" in clause_text or "2 percent" in clause_text:
                    add_issue("Late payment penalty exceeds the 1.5% monthly policy cap.", title, "MEDIUM")
                if "no advance payments" in clause_text:
                    add_issue("Advance payment language may conflict with company policy for high-value contracts.", title, "LOW")

            if "termination" in clause_type and ("15 days" in clause_text or "7 days" in clause_text):
                add_issue("Termination notice is shorter than the 30-day policy requirement.", title, "HIGH")

            if "liability" in clause_type:
                if "contract value" not in clause_text and "total liability" in clause_text:
                    add_issue("Liability cap is not tied to contract value.", title, "HIGH")
                if "client agrees to indemnify company" in clause_text and "company agrees to indemnify" not in clause_text:
                    add_issue("Indemnification appears one-sided instead of mutual.", title, "HIGH")

            if "data protection" in clause_type:
                if "gdpr" not in clause_text or "ccpa" not in clause_text:
                    add_issue("Data protection clause does not explicitly reference GDPR and CCPA requirements.", title, "MEDIUM")
                if "72 hours" not in clause_text:
                    add_issue("Breach notification timing is missing the 72-hour policy requirement.", title, "MEDIUM")

            if "intellectual property" in clause_type and "client ip" not in clause_text:
                add_issue("Client intellectual property protections are not explicitly described.", title, "LOW")

        return {
            "compliant": len(compliance_issues) == 0,
            "issues": compliance_issues,
            "recommendations": [f"Review {issue['issue']}" for issue in compliance_issues],
        }
