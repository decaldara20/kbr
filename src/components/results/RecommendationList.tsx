interface RecommendationListProps {
  recommendations: Array<Record<string, unknown>>;
}

export default function RecommendationList({
  recommendations,
}: RecommendationListProps) {
  return (
    <div className="bg-surface border border-border rounded-2xl p-5 sm:p-6 shadow-theme-sm h-full">
      <div className="flex items-center justify-between gap-2 mb-4">
        <h3 className="text-sm font-extrabold text-primary">
          Rekomendasi &amp; Langkah Tindakan
        </h3>
        <span className="text-xs font-mono font-bold px-2 py-0.5 rounded-md bg-primary-soft text-primary">
          {recommendations.length}
        </span>
      </div>

      <div className="space-y-3.5">
        {recommendations.map((rec, idx) => {
          const title = (rec.title as string) || `Rekomendasi #${idx + 1}`;
          const category = (rec.category as string) || "";
          const detail = (rec.detail as string) || "";
          const extraTip = (rec.extra_tip as string) || "";
          const steps = Array.isArray(rec.steps) ? (rec.steps as string[]) : null;

          return (
            <div
              key={`${title}-${idx}`}
              style={{ animationDelay: `${idx * 70}ms` }}
              className="animate-fade-slide-up p-4 sm:p-5 rounded-xl bg-surface-subtle border border-border hover:border-sage transition-colors"
            >
              {category && (
                <span className="inline-block text-[11px] font-semibold px-2.5 py-0.5 rounded-md bg-accent-soft text-accent border border-accent/25 mb-2">
                  {category}
                </span>
              )}

              <h4 className="text-sm sm:text-base font-bold text-primary leading-snug">
                {title}
              </h4>

              {detail && (
                <p className="text-xs sm:text-sm text-muted mt-1.5 leading-relaxed">
                  {detail}
                </p>
              )}

              {extraTip && (
                <div className="mt-3 p-3 rounded-lg bg-primary-soft/75 border border-primary/20 text-xs text-foreground leading-relaxed">
                  {extraTip}
                </div>
              )}

              {steps && steps.length > 0 && (
                <ol className="mt-3.5 space-y-2">
                  {steps.map((st, sIdx) => (
                    <li
                      key={sIdx}
                      className="flex items-start gap-2.5 p-2.5 rounded-lg bg-surface border border-border text-xs sm:text-sm text-foreground/95 leading-relaxed"
                    >
                      <span className="w-5 h-5 rounded-full bg-primary text-primary-foreground text-[11px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                        {sIdx + 1}
                      </span>
                      <span>{st}</span>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}