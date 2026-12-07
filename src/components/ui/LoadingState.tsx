interface LoadingStateProps {
  title?: string;
  subtitle?: string;
}

export default function LoadingState({
  title = "Menjalankan Mesin Penalaran KBR...",
  subtitle = "Mengevaluasi aturan ontologi akuarium air tawar, kompatibilitas biota, dan langkah mitigasi melalui backend FastAPI.",
}: LoadingStateProps) {
  return (
    <div
      role="status"
      aria-live="polite"
      className="mt-8 rounded-2xl bg-surface border border-border p-8 sm:p-10 shadow-theme-sm animate-fade-slide-up"
    >
      <div className="max-w-lg mx-auto flex flex-col items-center text-center">
        {/* Concentric Water Ripple Loader */}
        <div className="relative w-16 h-16 flex items-center justify-center mb-5">
          <span className="absolute inset-0 rounded-full border-2 border-accent/40 animate-ripple" />
          <span
            className="absolute inset-0 rounded-full border-2 border-primary/35 animate-ripple"
            style={{ animationDelay: "0.65s" }}
          />
          <div className="relative w-11 h-11 rounded-2xl bg-primary text-primary-foreground flex items-center justify-center shadow-theme-sm">
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M12 3v2.25m6.364.386-1.591 1.591M21 12h-2.25m-.386 6.364-1.591-1.591M12 18.75V21m-4.773-4.227-1.591 1.591M5.25 12H3m4.227-4.773L5.636 5.636M15.75 12a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0Z"
              />
            </svg>
          </div>
        </div>

        <h3 className="text-base sm:text-lg font-extrabold text-primary">
          {title}
        </h3>
        <p className="text-xs sm:text-sm text-muted mt-1.5 leading-relaxed">
          {subtitle}
        </p>

        {/* Live Request Indicators */}
        <div className="mt-6 w-full grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-left">
          {[
            "Validasi Fakta Input",
            "Inferensi SWRL / KBR",
            "Menyusun Rekomendasi",
          ].map((step, idx) => (
            <div
              key={step}
              className="px-3 py-2.5 rounded-xl bg-surface-subtle border border-border flex items-center gap-2"
            >
              <span
                className="w-2 h-2 rounded-full bg-accent animate-pulse shrink-0"
                style={{ animationDelay: `${idx * 250}ms` }}
              />
              <span className="text-[11px] font-semibold text-foreground/90 truncate">
                {step}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}