import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FileText, AlertTriangle, ShieldCheck, TrendingUp, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { RiskBadge } from "@/components/RiskBadge";
import { api } from "@/lib/api";
import type { Contract } from "@/lib/types";

function StatCard({ icon: Icon, label, value, color }: { icon: any; label: string; value: string; color: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card rounded-xl p-6"
    >
      <div className="flex items-center gap-4">
        <div className={`flex h-12 w-12 items-center justify-center rounded-lg ${color}`}>
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-2xl font-bold font-display text-foreground">{value}</p>
          <p className="text-sm text-muted-foreground">{label}</p>
        </div>
      </div>
    </motion.div>
  );
}

export default function Dashboard() {
  const [contracts, setContracts] = useState<Contract[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    api.listContracts()
      .then(setContracts)
      .catch(() => setContracts([]))
      .finally(() => setLoading(false));
  }, []);

  const highRisk = contracts.filter((c) => c.risk_level?.toLowerCase() === "high").length;
  const medRisk = contracts.filter((c) => c.risk_level?.toLowerCase() === "medium").length;
  const recent = [...contracts].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()).slice(0, 5);

  return (
    <div className="p-8 space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-display font-bold text-foreground">Dashboard</h1>
          <p className="text-muted-foreground mt-1">Contract risk analysis overview</p>
        </div>
        <Button onClick={() => navigate("/chat")} className="gap-2">
          <Plus className="h-4 w-4" /> Analyze Contract
        </Button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={FileText} label="Total Contracts" value={String(contracts.length)} color="bg-primary/10 text-primary" />
        <StatCard icon={AlertTriangle} label="High Risk" value={String(highRisk)} color="bg-risk-high/10 text-risk-high" />
        <StatCard icon={TrendingUp} label="Medium Risk" value={String(medRisk)} color="bg-risk-medium/10 text-risk-medium" />
        <StatCard icon={ShieldCheck} label="Low Risk" value={String(contracts.length - highRisk - medRisk)} color="bg-risk-low/10 text-risk-low" />
      </div>

      <div className="glass-card rounded-xl">
        <div className="border-b border-border px-6 py-4">
          <h2 className="text-lg font-display font-semibold text-foreground">Recent Analyses</h2>
        </div>
        {loading ? (
          <div className="p-8 text-center text-muted-foreground">Loading...</div>
        ) : recent.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="mx-auto h-12 w-12 text-muted-foreground/30" />
            <p className="mt-4 text-muted-foreground">No contracts analyzed yet</p>
            <Button variant="outline" className="mt-4" onClick={() => navigate("/chat")}>
              Upload your first contract
            </Button>
          </div>
        ) : (
          <div className="divide-y divide-border">
            {recent.map((c) => (
              <button
                key={c.id}
                onClick={() => navigate(`/contracts/${c.id}`)}
                className="flex w-full items-center justify-between px-6 py-4 text-left hover:bg-muted/50 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <FileText className="h-5 w-5 text-muted-foreground" />
                  <div>
                    <p className="text-sm font-medium text-foreground">{c.filename}</p>
                    <p className="text-xs text-muted-foreground">{new Date(c.created_at).toLocaleDateString()}</p>
                  </div>
                </div>
                <RiskBadge level={c.risk_level || "unknown"} />
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
