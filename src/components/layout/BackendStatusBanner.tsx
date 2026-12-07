import { API_BASE_URL } from "@/lib/constants";

interface BackendStatusBannerProps {
  connected: boolean;
  loading?: boolean;
  onRetry?: () => void;
}

export default function BackendStatusBanner({
  connected,
  loading = false,
  onRetry,
}: BackendStatusBannerProps) {
  if (connected || loading) return null;

  return (
    <div className="mb-6 rounded-2xl bg-status-warning-soft border border-status-warning-border px-4 py-3.5 flex flex-col lg:flex-row lg:items-center justify-between gap-3 text-xs text-status-warning">
      <div className="flex items-start gap-2.5">
        <span className="w-2 h-2 rounded-full bg-status-warning mt-1.5 shrink-0" />
        <p className="font-medium leading-relaxed">
          Mode Pratinjau (Katalog Fallback): Server Backend FastAPI belum aktif di{" "}
          <code className="font-mono bg-surface px-1.5 py-0.5 rounded border border-status-warning-border text-foreground">
            {API_BASE_URL}
          </code>
          . Jalankan server di terminal agar evaluasi KBR dapat diproses:
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-2 shrink-0">
        <code className="font-mono bg-panel-dark-bg text-panel-dark-fg border border-panel-dark-border px-3 py-1.5 rounded-lg text-[11px]">
          python -m uvicorn main:app --reload --app-dir . --port 8000
        </code>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="px-3 py-1.5 rounded-lg bg-surface hover:bg-primary-soft text-primary border border-border text-[11px] font-semibold transition-colors cursor-pointer"
          >
            Cek Ulang
          </button>
        )}
      </div>
    </div>
  );
}