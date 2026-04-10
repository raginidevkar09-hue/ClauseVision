import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Upload, Send, FileText, Loader2, Bot, User } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { ChatMessage, ContractAnalysis } from "@/lib/types";
import { RiskBadge } from "@/components/RiskBadge";

export default function ChatAnalyze() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content: "Welcome to **ContractGuard**. Upload a contract document or paste contract text below, and I'll analyze it for risks, extract key clauses, and provide a structured risk assessment.",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [lastAnalysis, setLastAnalysis] = useState<ContractAnalysis | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  const scrollToBottom = () => {
    setTimeout(() => messagesEndRef.current?.scrollIntoView({ behavior: "smooth" }), 100);
  };

  const addMessage = (msg: Omit<ChatMessage, "id" | "timestamp">) => {
    const newMsg: ChatMessage = { ...msg, id: crypto.randomUUID(), timestamp: new Date() };
    setMessages((prev) => [...prev, newMsg]);
    scrollToBottom();
    return newMsg;
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    addMessage({ role: "user", content: `📄 Uploaded: **${file.name}**` });
    setIsAnalyzing(true);
    addMessage({ role: "assistant", content: "Analyzing your contract... This may take a moment.", isLoading: true });

    try {
      const analysis = await api.analyzeContractUpload(file);
      setLastAnalysis(analysis);
      setMessages((prev) => {
        const filtered = prev.filter((m) => !m.isLoading);
        return [
          ...filtered,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: formatAnalysisResponse(analysis),
            timestamp: new Date(),
            contractId: analysis.contract?.id,
          },
        ];
      });
    } catch (err: any) {
      setMessages((prev) => prev.filter((m) => !m.isLoading));
      addMessage({ role: "assistant", content: `❌ Analysis failed: ${err.message}` });
    } finally {
      setIsAnalyzing(false);
      scrollToBottom();
    }
  };

  const handleSendText = async () => {
    if (!input.trim() || isAnalyzing) return;
    const text = input.trim();
    setInput("");

    addMessage({ role: "user", content: text });
    setIsAnalyzing(true);
    addMessage({ role: "assistant", content: "Analyzing contract text...", isLoading: true });

    try {
      const analysis = await api.analyzeContract({ contract_text: text });
      setLastAnalysis(analysis);
      setMessages((prev) => {
        const filtered = prev.filter((m) => !m.isLoading);
        return [
          ...filtered,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: formatAnalysisResponse(analysis),
            timestamp: new Date(),
            contractId: analysis.contract?.id,
          },
        ];
      });
    } catch (err: any) {
      setMessages((prev) => prev.filter((m) => !m.isLoading));
      addMessage({ role: "assistant", content: `❌ Analysis failed: ${err.message}` });
    } finally {
      setIsAnalyzing(false);
      scrollToBottom();
    }
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border px-6 py-4">
        <h1 className="text-xl font-display font-semibold text-foreground">Contract Analysis</h1>
        <p className="text-sm text-muted-foreground">Upload a document or paste contract text</p>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        <AnimatePresence>
          {messages.map((msg) => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex gap-3 ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              {msg.role === "assistant" && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground">
                  <Bot className="h-4 w-4" />
                </div>
              )}
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 text-sm ${
                  msg.role === "user"
                    ? "bg-primary text-primary-foreground"
                    : "glass-card"
                }`}
              >
                {msg.isLoading ? (
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>{msg.content}</span>
                  </div>
                ) : (
                  <div className="prose prose-sm max-w-none text-inherit">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                )}
                {msg.contractId && (
                  <Button
                    variant="outline"
                    size="sm"
                    className="mt-3"
                    onClick={() => navigate(`/contracts/${msg.contractId}`)}
                  >
                    View Full Analysis →
                  </Button>
                )}
              </div>
              {msg.role === "user" && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary text-secondary-foreground">
                  <User className="h-4 w-4" />
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-border p-4">
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <input ref={fileInputRef} type="file" className="hidden" accept=".pdf,.txt" onChange={handleFileUpload} />
          <Button variant="outline" size="icon" onClick={() => fileInputRef.current?.click()} disabled={isAnalyzing} title="Upload document">
            <Upload className="h-4 w-4" />
          </Button>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSendText();
              }
            }}
            placeholder="Paste contract text here or upload a document..."
            className="flex-1 resize-none rounded-xl border border-input bg-background px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring min-h-[48px] max-h-[200px]"
            rows={1}
          />
          <Button onClick={handleSendText} disabled={!input.trim() || isAnalyzing} size="icon">
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}

function formatAnalysisResponse(analysis: ContractAnalysis): string {
  const { summary, overall_risk_score, risks, clauses } = analysis;
  let md = `## ✅ Analysis Complete\n\n`;
  if (summary) md += `${summary}\n\n`;
  md += `**Overall Risk Score:** ${overall_risk_score ?? "N/A"}/100\n\n`;

  if (risks?.length) {
    md += `### ⚠️ Risks Identified (${risks.length})\n\n`;
    risks.slice(0, 5).forEach((r, i) => {
      md += `${i + 1}. **${r.category}** — ${r.severity}\n   ${r.description}\n\n`;
    });
  }

  if (clauses?.length) {
    md += `### 📋 Key Clauses (${clauses.length})\n\n`;
    clauses.slice(0, 5).forEach((c, i) => {
      md += `${i + 1}. **${c.clause_type}** — Risk: ${c.risk_level}\n`;
    });
  }

  return md;
}
