import StatusBadge from "@/components/ui/StatusBadge";
import MetricsDisplay from "./MetricsDisplay";
import type { DisplayMetricItem } from "@/lib/types";

interface ResultSummaryProps {
  taskName: string;
  overallStatus: string;
  statusLabel: string;
  summary: string;
  metrics: DisplayMetricItem[];
}

export default function ResultSummary({
  taskName,
  overallStatus,
  statusLabel,
  summary,
  metrics,
}: ResultSummaryProps) {
  return (
    <div className="bg-surface border border-border rounded-2xl p-6 sm:p-8 shadow-theme-sm animate-fade-slide-up">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <StatusBadge status={overallStatus} label={statusLabel} />
        <span className="text-[11px] font-mono font-semibold text-muted uppercase tracking-wider">
          {taskName}
        </span>
      </div>

      <p className="text-base sm:text-lg font-bold text-foreground leading-relaxed">
        {summary}
      </p>

      <MetricsDisplay metrics={metrics} />
    </div>
  );
}