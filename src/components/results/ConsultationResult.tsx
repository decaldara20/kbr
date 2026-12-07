import ResultSummary from "./ResultSummary";
import WarningList from "./WarningList";
import RecommendationList from "./RecommendationList";
import ReasoningTrace from "./ReasoningTrace";
import type { KBRConsultResponse } from "@/lib/types";

interface ConsultationResultProps {
  result: KBRConsultResponse;
}

export default function ConsultationResult({ result }: ConsultationResultProps) {
  const hasWarnings = result.warnings.length > 0;

  return (
    <section
      id="kbr-output"
      aria-label="Hasil Konsultasi Sistem Pakar"
      className="mt-8 space-y-6 scroll-mt-24"
    >
      {/* 1. Ringkasan Status & Display Metrics */}
      <ResultSummary
        taskName={result.task_name}
        overallStatus={result.overall_status}
        statusLabel={result.status_label}
        summary={result.summary}
        metrics={result.display_metrics}
      />

      {/* 2. Obat Diblokir (Kontraindikasi Keamanan Invertebrata) */}
      {result.blocked_items.length > 0 && (
        <div className="animate-fade-slide-up bg-status-danger-soft border border-status-danger-border rounded-2xl p-5 sm:p-6">
          <div className="flex items-center gap-2 mb-3">
            <svg
              className="w-4 h-4 text-status-danger shrink-0"
              fill="none"
              stroke="currentColor"
              strokeWidth={2.2}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z"
              />
            </svg>
            <h3 className="text-sm font-extrabold text-status-danger">
              Obat yang Diblokir demi Keamanan Ekosistem ({result.blocked_items.length})
            </h3>
          </div>
          <div className="space-y-2.5">
            {result.blocked_items.map((blk, i) => (
              <div
                key={`${blk.medication_id}-${i}`}
                className="p-3.5 rounded-xl bg-surface border border-status-danger-border text-xs sm:text-sm"
              >
                <p className="font-bold text-status-danger">{blk.medication_name}</p>
                <p className="text-muted mt-1 leading-relaxed">{blk.reason}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 3. Pertanyaan Lanjutan (Jika Disediakan Backend) */}
      {result.follow_up_questions && result.follow_up_questions.length > 0 && (
        <div className="animate-fade-slide-up bg-status-info-soft border border-status-info-border rounded-2xl p-5 sm:p-6">
          <h3 className="text-sm font-extrabold text-status-info mb-2.5">
            Observasi Lanjutan yang Disarankan ({result.follow_up_questions.length})
          </h3>
          <ul className="space-y-2">
            {result.follow_up_questions.map((fq, idx) => (
              <li
                key={`${fq.question_id}-${idx}`}
                className="flex items-start gap-2.5 p-3 rounded-xl bg-surface border border-status-info-border text-xs sm:text-sm text-foreground/95"
              >
                <span className="w-5 h-5 rounded-full bg-status-info text-status-info-fg text-[11px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                  ?
                </span>
                <span>{fq.question}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 4. Peringatan & Rekomendasi Tindakan */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {hasWarnings && (
          <div className="lg:col-span-5">
            <WarningList warnings={result.warnings} />
          </div>
        )}

        <div className={hasWarnings ? "lg:col-span-7" : "lg:col-span-12"}>
          <RecommendationList recommendations={result.recommendations} />
        </div>
      </div>

      {/* 5. Academic Layer Accordion (Tertutup Default) */}
      <ReasoningTrace
        traces={result.reasoning_trace}
        engineMode={result.engine_mode}
      />
    </section>
  );
}