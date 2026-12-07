import type { DisplayMetricItem } from "@/lib/types";

interface MetricsDisplayProps {
  metrics: DisplayMetricItem[];
}

export default function MetricsDisplay({ metrics }: MetricsDisplayProps) {
  if (!metrics.length) return null;

  return (
    <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {metrics.map((m, idx) => {
        const toneStyles =
          m.tone === "danger"
            ? "bg-status-danger-soft border-status-danger-border"
            : m.tone === "warning"
            ? "bg-status-warning-soft border-status-warning-border"
            : m.tone === "good"
            ? "bg-status-good-soft border-status-good-border"
            : "bg-surface-subtle border-border";

        const valueTone =
          m.tone === "danger"
            ? "text-status-danger"
            : m.tone === "warning"
            ? "text-status-warning"
            : m.tone === "good"
            ? "text-status-good"
            : "text-primary";

        return (
          <div
            key={`${m.label}-${idx}`}
            style={{ animationDelay: `${idx * 60}ms` }}
            className={`animate-fade-slide-up p-4 rounded-xl border transition-shadow hover:shadow-theme-sm ${toneStyles}`}
          >
            <p className="text-[11px] font-semibold text-muted">{m.label}</p>
            <p className={`text-sm sm:text-base font-extrabold mt-1 ${valueTone}`}>
              {m.value}
            </p>
            {m.subtext && (
              <p className="text-[11px] text-muted mt-1 leading-snug">{m.subtext}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}