interface EmptyStateProps {
  title: string;
  description: string;
  onLoadExample?: () => void;
}

export default function EmptyState({
  title,
  description,
  onLoadExample,
}: EmptyStateProps) {
  return (
    <div className="mt-8 rounded-2xl bg-surface/80 border border-dashed border-border p-8 sm:p-10 text-center">
      <div className="w-12 h-12 rounded-2xl bg-primary-soft text-primary flex items-center justify-center mx-auto mb-4">
        <svg
          className="w-6 h-6"
          fill="none"
          stroke="currentColor"
          strokeWidth={1.8}
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M9.75 3.104v5.714a2.25 2.25 0 0 1-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 0 1 4.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0 1 12 15a9.065 9.065 0 0 0-6.23-.693L5 14.5m14.8.8 1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0 1 12 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5"
          />
        </svg>
      </div>
      <h3 className="text-sm sm:text-base font-bold text-primary">{title}</h3>
      <p className="text-xs sm:text-sm text-muted max-w-md mx-auto mt-1.5 leading-relaxed">
        {description}
      </p>
      {onLoadExample && (
        <button
          type="button"
          onClick={onLoadExample}
          className="mt-4 inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-surface hover:bg-accent-soft text-primary hover:text-accent border border-border hover:border-accent/50 text-xs font-semibold transition-all cursor-pointer"
        >
          <span>Gunakan Contoh Kasus Siap Uji</span>
        </button>
      )}
    </div>
  );
}