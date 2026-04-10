import type { Contract, ContractAnalysis, Clause, Risk } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  healthCheck: () => request<{ status: string }>("/health"),

  listContracts: () => request<Contract[]>("/contracts/"),

  getContractAnalysis: (id: string) => request<ContractAnalysis>(`/contracts/${id}`),

  getContractClauses: (id: string) => request<Clause[]>(`/contracts/${id}/clauses`),

  getContractRisks: (id: string) => request<Risk[]>(`/contracts/${id}/risks`),

  deleteContract: (id: string) => request<void>(`/contracts/${id}`, { method: "DELETE" }),

  analyzeContract: (data: { contract_text: string }) =>
    request<ContractAnalysis>("/analyze", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  analyzeContractUpload: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return fetch(`${API_BASE}/analyze/upload`, {
      method: "POST",
      body: formData,
    }).then(async (res) => {
      if (!res.ok) throw new Error(await res.text());
      return res.json() as Promise<ContractAnalysis>;
    });
  },
};
