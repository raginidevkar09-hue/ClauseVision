import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { ArrowLeft, AlertTriangle, FileText, ShieldCheck, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { RiskBadge } from "@/components/RiskBadge";
import { api } from "@/lib/api";
import type { ContractAnalysis, Clause, Risk } from "@/lib/types";

export default function ContractDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState<ContractAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"overview" | "clauses" | "risks">("overview");

  useEffect(() => {
    if (!id) return;
    api.getContractAnalysis(id)
      .then(setAnalysis)
      .catch(() => setAnalysis(null))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="flex h-screen flex-col items-center justify-center gap-4">
        <p className="text-muted-foreground">Contract not found</p>
        <Button variant="outline" onClick={() => navigate("/contracts")}>Go back</Button>
      </div>
    );
  }

  const { contract, clauses, risks, overall_risk_score, summary } = analysis;

  const riskColor =
    overall_risk_score >= 70 ? "text-risk-high" : overall_risk_score >= 40 ? "text-risk-medium" : "text-risk-low";

  return (
    <div className="p-8 space-y-6">
      <Button variant="ghost" className="gap-2" onClick={() => navigate("/contracts")}>
        <ArrowLeft className="h-4 w-4" /> Back
      </Button>

      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card rounded-xl p-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-display font-bold text-foreground">{contract.filename}</h1>
            <p className="text-sm text-muted-foreground mt-1">Analyzed on {new Date(contract.created_at).toLocaleDateString()}</p>
          </div>
          <div className="text-right">
            <p className={`text-4xl font-bold font-display ${riskColor}`}>{overall_risk_score}</p>
            <p className="text-xs text-muted-foreground">Risk Score</p>
          </div>
        </div>
        {summary && <p className="mt-4 text-sm text-muted-foreground leading-relaxed">{summary}</p>}
      </motion.div>

      <div className="flex gap-1 border-b border-border">
        {(["overview", "clauses", "risks"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium capitalize transition-colors border-b-2 -mb-px ${
              tab === t ? "border-primary text-foreground" : "border-transparent text-muted-foreground hover:text-foreground"
            }`}
          >
            {t} {t === "clauses" ? `(${clauses?.length || 0})` : t === "risks" ? `(${risks?.length || 0})` : ""}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <div className="grid gap-4 md:grid-cols-3">
          <div className="glass-card rounded-xl p-5">
            <div className="flex items-center gap-2 text-muted-foreground mb-2">
              <FileText className="h-4 w-4" /> <span className="text-xs font-semibold uppercase">Clauses</span>
            </div>
            <p className="text-3xl font-bold font-display text-foreground">{clauses?.length || 0}</p>
          </div>
          <div className="glass-card rounded-xl p-5">
            <div className="flex items-center gap-2 text-muted-foreground mb-2">
              <AlertTriangle className="h-4 w-4" /> <span className="text-xs font-semibold uppercase">Risks</span>
            </div>
            <p className="text-3xl font-bold font-display text-foreground">{risks?.length || 0}</p>
          </div>
          <div className="glass-card rounded-xl p-5">
            <div className="flex items-center gap-2 text-muted-foreground mb-2">
              <ShieldCheck className="h-4 w-4" /> <span className="text-xs font-semibold uppercase">Status</span>
            </div>
            <p className="text-lg font-semibold text-foreground capitalize">{contract.status}</p>
          </div>
        </div>
      )}

      {tab === "clauses" && (
        <div className="space-y-3">
          {clauses?.map((c: Clause) => (
            <motion.div key={c.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card rounded-xl p-5">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-semibold text-foreground">{c.clause_type}</span>
                <RiskBadge level={c.risk_level} />
              </div>
              <p className="text-sm text-muted-foreground leading-relaxed">{c.text}</p>
              {c.explanation && <p className="mt-2 text-xs text-muted-foreground/70 italic">{c.explanation}</p>}
            </motion.div>
          ))}
          {!clauses?.length && <p className="text-center text-muted-foreground py-8">No clauses extracted</p>}
        </div>
      )}

      {tab === "risks" && (
        <div className="space-y-3">
          {risks?.map((r: Risk) => (
            <motion.div key={r.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card rounded-xl p-5">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-semibold text-foreground">{r.category}</span>
                <RiskBadge level={r.severity} />
              </div>
              <p className="text-sm text-muted-foreground leading-relaxed">{r.description}</p>
              {r.recommendation && (
                <div className="mt-3 rounded-lg bg-muted/50 p-3">
                  <p className="text-xs font-semibold text-foreground mb-1">Recommendation</p>
                  <p className="text-xs text-muted-foreground">{r.recommendation}</p>
                </div>
              )}
            </motion.div>
          ))}
          {!risks?.length && <p className="text-center text-muted-foreground py-8">No risks identified</p>}
        </div>
      )}
    </div>
  );
}
