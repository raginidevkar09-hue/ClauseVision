export interface Contract {
  id: string;
  filename: string;
  status: string;
  created_at: string;
  overall_risk_score?: number;
  risk_level?: string;
  summary?: string;
}

export interface Clause {
  id: string;
  clause_type: string;
  text: string;
  risk_level: string;
  risk_score: number;
  explanation?: string;
}

export interface Risk {
  id: string;
  category: string;
  severity: string;
  description: string;
  clause_reference?: string;
  recommendation?: string;
}

export interface ContractAnalysis {
  contract: Contract;
  clauses: Clause[];
  risks: Risk[];
  overall_risk_score: number;
  summary: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
  contractId?: string;
  isLoading?: boolean;
}
