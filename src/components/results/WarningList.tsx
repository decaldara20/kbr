import type { WarningItem } from "@/lib/types";

interface WarningListProps {
  warnings: WarningItem[];
}

export default function WarningList({ warnings }: WarningListProps) {
  if (!warnings.length) return null;

  return (
    <div className="bg-surface border border-border rounded-2xl p-5 sm:p-6 shadow-theme-sm h-full">
      <div className="flex items-center justify-between gap-2 mb-4">
        <h3 className="text-sm font-extrabold text-primary">
          Catatan &amp; Potensi Kendala
        </h3>
        <span className="text-xs font-mono font-bold px-2 py-0.5 rounded-md bg-surface-subtle text-muted border border-border">
          {warnings.length}
        </span>
      </div>

      <div className="space-y-3">
        {warnings.map((w, idx) => {
          const cardClass =
            w.severity === "HIGH"
              ? "bg-status-danger-soft border-status-danger-border"
              : w.severity === "MEDIUM"
              ? "bg-status-warning-soft border-status-warning-border"
              : "bg-surface-subtle border-border";

          const badgeClass =
            w.severity === "HIGH"
              ? "bg-status-danger text-status-danger-fg"
              : w.severity === "MEDIUM"
              ? "bg-status-warning text-status-warning-fg"
              : "bg-primary-soft text-primary";

          return (
            <div
              key={`${w.code}-${idx}`}
              style={{ animationDelay: `${idx * 70}ms` }}
              className={`animate-fade-slide-up p-4 rounded-xl border text-xs leading-relaxed ${cardClass}`}
            >
              <span
                className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded-md mb-2 ${badgeClass}`}
              >
                {w.badge_label}
              </span>
              <p className="text-sm font-bold text-foreground">{w.title}</p>
              <p className="text-foreground/85 mt-1 leading-relaxed">{w.message}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}