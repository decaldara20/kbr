"use client";

import { useState } from "react";
import type { RuleTraceItem } from "@/lib/types";

interface ReasoningTraceProps {
  traces: RuleTraceItem[];
  engineMode: string;
}

export default function ReasoningTrace({
  traces,
  engineMode,
}: ReasoningTraceProps) {
  const [open, setOpen] = useState(false);

  if (!traces.length) return null;

  const engineLabel =
    engineMode === "OWLREADY2_PELLET_REASONER"
      ? "Owlready2 Pellet SWRL"
      : engineMode === "PYTHON_DETERMINISTIC_SWRL_MIRROR"
      ? "Deterministic SWRL Engine"
      : engineMode || "Deterministic SWRL Engine";

  const gridColsClass =
    traces.length === 1 ? "grid-cols-1" : "grid-cols-1 md:grid-cols-2";

  return (
    <div className="rounded-2xl border border-border bg-surface overflow-hidden shadow-theme-sm">
      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        className="w-full px-6 py-4 flex items-center justify-between gap-3 text-left bg-surface-subtle hover:bg-primary-soft/60 transition-colors cursor-pointer"
      >
        <div>
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider text-muted">
            Mode Akademis • Evaluasi KBR
          </span>
          <p className="text-sm font-bold text-primary mt-0.5">
            Jejak Penalaran Aturan ({traces.length} Aturan Aktif • {engineLabel})
          </p>
        </div>

        <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg bg-surface border border-border text-primary shrink-0">
          <span>{open ? "Tutup" : "Buka Detail"}</span>
          <svg
            className={`w-3.5 h-3.5 transition-transform duration-300 ${
              open ? "rotate-180" : ""
            }`}
            fill="none"
            stroke="currentColor"
            strokeWidth={2.2}
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="m19 9-7 7-7-7" />
          </svg>
        </span>
      </button>

      {/* Smooth Accordion Transition via CSS Grid */}
      <div
        className={`grid transition-[grid-template-rows,opacity] duration-300 ease-out ${
          open ? "grid-rows-[1fr] opacity-100" : "grid-rows-[0fr] opacity-0"
        }`}
      >
        <div className="overflow-hidden">
          <div className="p-5 sm:p-6 bg-panel-dark-bg text-panel-dark-fg border-t border-panel-dark-border">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-4 mb-4 border-b border-panel-dark-border text-xs font-mono text-panel-dark-muted">
              <span>Engine Mode: {engineMode}</span>
              <span>Total Fired Rules: {traces.length}</span>
            </div>

            <div className={`grid ${gridColsClass} gap-4`}>
              {traces.map((tr, idx) => (
                <div
                  key={`${tr.rule_id}-${idx}`}
                  className="p-4 rounded-xl bg-panel-dark-surface border border-panel-dark-border flex flex-col justify-between gap-3 min-w-0"
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                      <span className="text-xs font-mono font-bold text-panel-dark-accent break-words">
                        {tr.rule_id}
                      </span>
                      <div className="flex flex-wrap items-center gap-1.5">
                        {tr.task_domain && (
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-panel-dark-surface border border-panel-dark-border text-panel-dark-fg">
                            {tr.task_domain}
                          </span>
                        )}
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-accent/25 text-panel-dark-fg border border-accent/45">
                          {tr.inference_type}
                        </span>
                      </div>
                    </div>

                    <p className="text-[11px] font-mono text-panel-dark-muted mb-1">
                      Premis Terpenuhi:
                    </p>
                    <ul className="list-disc list-inside text-xs text-panel-dark-fg/95 space-y-0.5 break-words">
                      {tr.premises_matched.map((p, pIdx) => (
                        <li key={pIdx}>{p}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="pt-3 border-t border-panel-dark-border space-y-1.5 min-w-0">
                    <p className="font-mono text-panel-dark-accent text-[11px] leading-relaxed break-words">
                      ⇒ {tr.inferred_conclusion}
                    </p>
                    {tr.actionable_directive && (
                      <p className="text-[11px] text-panel-dark-muted leading-relaxed break-words">
                        <span className="font-mono text-panel-dark-fg/80">Directive: </span>
                        {tr.actionable_directive}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}