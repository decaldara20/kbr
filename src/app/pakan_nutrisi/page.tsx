"use client";

import { useState } from "react";
import PageHeader from "@/components/layout/PageHeader";
import BackendStatusBanner from "@/components/layout/BackendStatusBanner";
import SpeciesPicker from "@/components/ui/SpeciesPicker";
import LoadingState from "@/components/ui/LoadingState";
import EmptyState from "@/components/ui/EmptyState";
import ConsultationResult from "@/components/results/ConsultationResult";
import { useKBRCatalog } from "@/hooks/useKBRCatalog";
import { useKBRConsultation } from "@/hooks/useKBRConsultation";
import { LABEL_CLASS, SELECT_CLASS, TASK_ROUTES } from "@/lib/constants";
import type {
  Task3CareGoal,
  Task3GrowthStage,
  Task3Payload,
} from "@/lib/types";

const META = TASK_ROUTES[2];

export default function PakanNutrisiPage() {
  const {
    catalog,
    speciesLookup,
    backendConnected,
    setBackendConnected,
    catalogLoading,
    retryCatalog,
  } = useKBRCatalog();

  const { loading, errorMsg, result, executeTask, resetResult } =
    useKBRConsultation({ onConnectionChange: setBackendConnected });

  // State Task 3 (Identik dengan kontrak baseline)
  const [speciesIds, setSpeciesIds] = useState<string[]>([
    "Paracheirodon_innesi",
    "Corydoras_panda",
  ]);
  const [growthStage, setGrowthStage] = useState<Task3GrowthStage>("dewasa");
  const [careGoal, setCareGoal] = useState<Task3CareGoal>("harian");

  function loadDemoPreset() {
    resetResult();
    setSpeciesIds([
      "Paracheirodon_innesi",
      "Corydoras_panda",
      "Channa_marulioides",
    ]);
    setGrowthStage("dewasa");
    setCareGoal("pertumbuhan");
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const payload: Task3Payload = {
      species_ids: speciesIds,
      fish_growth_stage: growthStage,
      care_goal: careGoal,
    };
    executeTask(META.endpoint, payload);
  }

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-8 sm:py-12">
      <PageHeader
        badge={META.badge}
        title={META.title}
        description={META.fullDesc}
        breadcrumbLabel={META.shortTitle}
        backendConnected={backendConnected}
        catalogLoading={catalogLoading}
        onLoadDemo={loadDemoPreset}
      />

      <BackendStatusBanner
        connected={backendConnected}
        loading={catalogLoading}
        onRetry={retryCatalog}
      />

      <div className="bg-surface border border-border rounded-2xl shadow-theme-sm overflow-hidden">
        <form onSubmit={handleSubmit} className="p-6 sm:p-8 space-y-6">
          {/* 1. Penghuni Akuarium */}
          <div>
            <label className={LABEL_CLASS}>1. Pilih Penghuni Akuarium</label>
            <SpeciesPicker
              speciesList={catalog.species}
              selectedIds={speciesIds}
              onSelect={(id) => setSpeciesIds((prev) => [...prev, id])}
            />
            <div className="flex flex-wrap gap-2 mt-3">
              {speciesIds.map((id) => {
                const sp = speciesLookup[id];
                return (
                  <span
                    key={id}
                    className="animate-chip-in inline-flex items-center gap-2 bg-accent-soft text-foreground border border-accent/40 text-xs font-semibold px-3 py-1.5 rounded-lg"
                  >
                    <span>{sp?.common_name_id || id}</span>
                    {sp && (
                      <span className="text-[10px] font-mono text-muted">
                        ({sp.diet_type} • {sp.swimming_zone})
                      </span>
                    )}
                    <button
                      type="button"
                      onClick={() =>
                        setSpeciesIds((prev) => prev.filter((x) => x !== id))
                      }
                      className="text-muted hover:text-status-danger cursor-pointer transition-colors"
                      aria-label={`Hapus ${sp?.common_name_id || id}`}
                    >
                      ✕
                    </button>
                  </span>
                );
              })}
            </div>
          </div>

          {/* 2. Fase Ukuran & Fokus Perawatan */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="t3-stage" className={LABEL_CLASS}>
                2. Fase Ukuran Ikan Saat Ini
              </label>
              <select
                id="t3-stage"
                value={growthStage}
                onChange={(e) =>
                  setGrowthStage(e.target.value as Task3GrowthStage)
                }
                className={SELECT_CLASS}
              >
                <option value="bibit">Bibit / Anakan Kecil</option>
                <option value="dewasa">Remaja / Dewasa</option>
              </select>
            </div>

            <div>
              <label htmlFor="t3-goal" className={LABEL_CLASS}>
                3. Fokus Perawatan
              </label>
              <select
                id="t3-goal"
                value={careGoal}
                onChange={(e) => setCareGoal(e.target.value as Task3CareGoal)}
                className={SELECT_CLASS}
              >
                <option value="harian">Kesehatan &amp; Pemeliharaan Harian</option>
                <option value="pertumbuhan">Percepat Pertumbuhan &amp; Postur</option>
                <option value="warna">Cerahkan Corak Warna</option>
              </select>
            </div>
          </div>

          <div className="pt-2 border-t border-divider">
            <button
              type="submit"
              disabled={loading || speciesIds.length === 0}
              className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-primary-foreground px-7 py-3.5 rounded-xl font-semibold text-sm shadow-theme-sm transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Menyusun Rekomendasi..." : "Lihat Rekomendasi Pakan"}
            </button>
          </div>
        </form>
      </div>

      {errorMsg && (
        <div
          role="alert"
          className="mt-6 rounded-xl bg-status-danger-soft border border-status-danger-border p-4 text-xs sm:text-sm text-status-danger font-medium animate-fade-slide-up"
        >
          {errorMsg}
        </div>
      )}

      {loading && (
        <LoadingState
          title="Menyusun Strategi Pakan & Nutrisi..."
          subtitle="Memetakan kebutuhan nutrisi berdasarkan tipe diet, zona makan (top/middle/bottom), fase pertumbuhan, dan target perawatan."
        />
      )}

      {!loading && result && <ConsultationResult result={result} />}

      {!loading && !result && !errorMsg && (
        <EmptyState
          title="Rekomendasi Nutrisi Siap Disusun"
          description="Pilih penghuni akuarium beserta fase pertumbuhan dan tujuan perawatan untuk melihat jadwal serta jenis pakan yang direkomendasikan."
          onLoadExample={loadDemoPreset}
        />
      )}
    </div>
  );
}