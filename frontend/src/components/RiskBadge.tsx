import { cn } from "@/lib/utils";

interface RiskBadgeProps {
  level: string;
  className?: string;
}

export function RiskBadge({ level, className }: RiskBadgeProps) {
  const normalized = level?.toLowerCase() || "unknown";
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold",
        normalized === "high" && "bg-risk-high/15 text-risk-high",
        normalized === "medium" && "bg-risk-medium/15 text-risk-medium",
        normalized === "low" && "bg-risk-low/15 text-risk-low",
        !["high", "medium", "low"].includes(normalized) && "bg-muted text-muted-foreground",
        className
      )}
    >
      {level || "Unknown"}
    </span>
  );
}
