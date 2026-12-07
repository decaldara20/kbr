"use client";

import { useMemo, useState } from "react";
import PageHeader from "@/components/layout/PageHeader";
import BackendStatusBanner from "@/components/layout/BackendStatusBanner";
import SpeciesPicker from "@/components/ui/SpeciesPicker";
import LoadingState from "@/components/ui/LoadingState";
import EmptyState from "@/components/ui/EmptyState";
import ConsultationResult from "@/components/results/ConsultationResult";
import { useKBRCatalog } from "@/hooks/useKBRCatalog";
import { useKBRConsultation } from "@/hooks/useKBRConsultation";
import { LABEL_CLASS, TASK_ROUTES } from "@/lib/constants";
import type { Task5Payload } from "@/lib/types";

const META = TASK_ROUTES[4];

export default function AlurPengobatanPage() {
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

  // State Task 5 (Identik dengan kontrak baseline)
  const [sickSpecies, setSickSpecies] = useState<string>("Poecilia_reticulata");
  const [symptoms, setSymptoms] = useState<string[]>([
    "Gejala_Bintik_Putih_Garam",
  ]);
  const [tankmates, setTankmates] = useState<string[]>(["Neocaridina_davidi"]);
  const [manualInvertFlag, setManualInvertFlag] = useState<boolean>(true);

  const hasCopperSensitiveTankmate = useMemo(() => {
    return tankmates.some((id) => speciesLookup[id]?.copper_sensitive);
  }, [tankmates, speciesLookup]);

  function loadDemoPreset() {
    resetResult();
    setSickSpecies("Poecilia_reticulata");
    setSymptoms(["Gejala_Bintik_Putih_Garam"]);
    setTankmates(["Neocaridina_davidi"]);
    setManualInvertFlag(true);
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const payload: Task5Payload = {
      sick_species_id: sickSpecies,
      visual_symptom_ids: symptoms,
      tankmate_species_ids: tankmates,
      has_invertebrates_manual_flag: manualInvertFlag,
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
          {/* 1 & 2. Ikan Sakit & Teman Satu Akuarium */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label className={LABEL_CLASS}>
                1. Ikan yang Terluka atau Sakit
              </label>
              <SpeciesPicker
                speciesList={catalog.species}
                selectedIds={[sickSpecies]}
                onSelect={(id) => setSickSpecies(id)}
                singleMode
                placeholder={`Terpilih: ${
                  speciesLookup[sickSpecies]?.common_name_id || sickSpecies
                }`}
              />
              <p className="text-[11px] text-muted mt-1.5">
                Terpilih saat ini:{" "}
                <strong className="text-primary">
                  {speciesLookup[sickSpecies]?.common_name_id || sickSpecies}
                </strong>
              </p>
            </div>

            <div>
              <label className={LABEL_CLASS}>
                2. Penghuni Lain di Tangki (Opsional)
              </label>
              <SpeciesPicker
                speciesList={catalog.species}
                selectedIds={tankmates}
                onSelect={(id) => setTankmates((prev) => [...prev, id])}
                placeholder="Tambah teman tangki (mis. Udang Red Cherry, Keong Tanduk)..."
              />
              <div className="flex flex-wrap gap-1.5 mt-2.5">
                {tankmates.map((id) => {
                  const sp = speciesLookup[id];
                  return (
                    <span
                      key={id}
                      className="animate-chip-in inline-flex items-center gap-1.5 bg-accent-soft text-foreground border border-accent/40 text-xs font-semibold px-2.5 py-1 rounded-lg"
                    >
                      <span>{sp?.common_name_id || id}</span>
                      {sp?.copper_sensitive && (
                        <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-status-warning-soft text-status-warning border border-status-warning-border">
                          Invertebrata
                        </span>
                      )}
                      <button
                        type="button"
                        onClick={() =>
                          setTankmates((prev) => prev.filter((x) => x !== id))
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
          </div>

          {/* 3. Gejala Visual & Luka Fisik */}
          <div>
            <label className={LABEL_CLASS}>
              3. Pilih Tanda Fisik yang Terlihat pada Tubuh Ikan
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {catalog.task5_visual_symptoms.map((sym) => {
                const checked = symptoms.includes(sym.symptom_id);
                return (
                  <button
                    key={sym.symptom_id}
                    type="button"
                    onClick={() =>
                      setSymptoms((prev) =>
                        checked
                          ? prev.filter((x) => x !== sym.symptom_id)
                          : [...prev, sym.symptom_id]
                      )
                    }
                    className={`text-left px-4 py-3 rounded-xl text-xs border transition-all duration-200 cursor-pointer flex items-center justify-between gap-2.5 ${
                      checked
                        ? "bg-accent-soft text-foreground border-accent ring-1 ring-accent/35 font-semibold"
                        : "bg-surface text-foreground/85 border-border hover:border-sage font-medium"
                    }`}
                  >
                    <span className="leading-relaxed">
                      {checked ? "✓ " : "○ "}
                      {sym.symptom_label}
                    </span>
                    <span
                      className={`text-[10px] font-semibold px-2 py-0.5 rounded-md shrink-0 ${
                        sym.is_physical_injury
                          ? "bg-primary-soft text-primary"
                          : "bg-surface-subtle text-muted"
                      }`}
                    >
                      {sym.is_physical_injury ? "Luka Fisik" : "Penyakit"}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* 4. Deteksi & Flag Keberadaan Udang/Keong (Copper Protection) */}
          <div
            className={`p-4 rounded-xl border transition-colors ${
              manualInvertFlag || hasCopperSensitiveTankmate
                ? "bg-status-warning-soft border-status-warning-border"
                : "bg-surface-subtle border-border"
            }`}
          >
            <label className="flex items-start gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={manualInvertFlag}
                onChange={(e) => setManualInvertFlag(e.target.checked)}
                className="w-4 h-4 mt-0.5 accent-primary rounded"
              />
              <div>
                <p className="text-xs sm:text-sm font-bold text-primary">
                  Di dalam akuarium ini juga terdapat udang hias atau keong hias
                </p>
                <p className="text-xs text-muted mt-0.5 leading-relaxed">
                  Sistem akan otomatis menyaring dan memblokir obat berbahan tembaga (Copper) yang berbahaya bagi udang maupun keong.
                </p>
                {hasCopperSensitiveTankmate && (
                  <p className="text-[11px] font-semibold text-status-warning mt-1.5">
                    Terdeteksi penghuni tangki peka tembaga pada daftar teman satu akuarium.
                  </p>
                )}
              </div>
            </label>
          </div>

          <div className="pt-2 border-t border-divider">
            <button
              type="submit"
              disabled={loading || symptoms.length === 0}
              className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-primary-foreground px-7 py-3.5 rounded-xl font-semibold text-sm shadow-theme-sm transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading
                ? "Menyusun Alur Pengobatan..."
                : "Diagnosa & Tampilkan Alur Pengobatan"}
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
          title="Menyusun Alur Pengobatan & Filter Keamanan..."
          subtitle="Membedakan luka fisik vs indikasi penyakit serta menyaring obat berkontraindikasi terhadap invertebrata."
        />
      )}

      {!loading && result && <ConsultationResult result={result} />}

      {!loading && !result && !errorMsg && (
        <EmptyState
          title="Alur Pengobatan Siap Dianalisis"
          description="Pilih ikan yang sakit, teman satu akuarium, dan tanda visual pada tubuh ikan untuk melihat langkah penanganan yang aman."
          onLoadExample={loadDemoPreset}
        />
      )}
    </div>
  );
}