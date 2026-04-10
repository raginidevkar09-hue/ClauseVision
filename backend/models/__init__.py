from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class Clause(BaseModel):
    clause: str
    text: str
    risk_level: Optional[str] = None
    risk_reason: Optional[str] = None

class RiskAssessment(BaseModel):
    contract_id: str
    overall_risk: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    clauses: List[Clause]
    policy_violations: List[Dict[str, Any]]
    recommendations: List[str]
    analysis_date: datetime = datetime.now()

class ContractAnalysisRequest(BaseModel):
    file_path: str
    contract_id: Optional[str] = None

class PolicyDocument(BaseModel):
    title: str
    content: str
    category: str
    effective_date: Optional[datetime] = None