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
import type { Task4Payload, TriStateString } from "@/lib/types";

const META = TASK_ROUTES[3];

export default function DiagnosaKendalaPage() {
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

  // State Task 4 (Identik dengan kontrak baseline)
  const [complaint, setComplaint] = useState<string>(
    "Gejala_Tidak_Nafsu_Makan"
  );
  const [targetSpecies, setTargetSpecies] = useState<string>(
    "Poecilia_reticulata"
  );
  const [waterSource, setWaterSource] = useState<string>("Air_PDAM_Endapan");
  const [roomCondition, setRoomCondition] = useState<string>("Ruang_Ber_AC");
  const [hasHeater, setHasHeater] = useState<TriStateString>("false");
  const [waterObs, setWaterObs] = useState<string[]>([
    "Tangki_Baru_Kurang_14_Hari",
  ]);
  const [isChased, setIsChased] = useState<TriStateString>("false");

  function loadDemoPreset() {
    resetResult();
    setComplaint("Gejala_Tidak_Nafsu_Makan");
    setTargetSpecies("Poecilia_reticulata");
    setWaterSource("Air_PDAM_Langsung");
    setRoomCondition("Ruang_Ber_AC");
    setHasHeater("false");
    setWaterObs(["Tangki_Baru_Kurang_14_Hari", "Air_Berkabut_Putih"]);
    setIsChased("false");
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const payload: Task4Payload = {
      primary_complaint_id: complaint,
      target_species_id: targetSpecies || null,
      water_source_id: waterSource || null,
      room_condition_id: roomCondition || null,
      has_heater: hasHeater === "unknown" ? null : hasHeater === "true",
      water_observations: waterObs,
      is_chased_by_other_fish:
        isChased === "unknown" ? null : isChased === "true",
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
          {/* 1 & 2. Keluhan Utama & Spesies Target */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="t4-complaint" className={LABEL_CLASS}>
                1. Keluhan Utama yang Diamati
              </label>
              <select
                id="t4-complaint"
                value={complaint}
                onChange={(e) => setComplaint(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.task4_complaints.map((c) => (
                  <option key={c.symptom_id} value={c.symptom_id}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className={LABEL_CLASS}>
                2. Spesies Ikan yang Bermasalah (Opsional)
              </label>
              <SpeciesPicker
                speciesList={catalog.species}
                selectedIds={targetSpecies ? [targetSpecies] : []}
                onSelect={(id) => setTargetSpecies(id)}
                singleMode
                showClearButton
                onClear={() => setTargetSpecies("")}
                placeholder={
                  targetSpecies
                    ? `Terpilih: ${
                        speciesLookup[targetSpecies]?.common_name_id ||
                        targetSpecies
                      }`
                    : "Ketik nama ikan (opsional)..."
                }
              />
            </div>
          </div>

          {/* 3. Observasi Kondisi Air */}
          <div>
            <label className={LABEL_CLASS}>
              3. Kondisi Air &amp; Usia Akuarium yang Terlihat Saat Ini
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {catalog.water_observations.map((obs) => {
                const checked = waterObs.includes(obs.id);
                return (
                  <button
                    key={obs.id}
                    type="button"
                    onClick={() =>
                      setWaterObs((prev) =>
                        checked
                          ? prev.filter((x) => x !== obs.id)
                          : [...prev, obs.id]
                      )
                    }
                    className={`text-left px-3.5 py-2.5 rounded-xl text-xs font-semibold border transition-all duration-200 cursor-pointer ${
                      checked
                        ? "bg-accent-soft text-foreground border-accent ring-1 ring-accent/35"
                        : "bg-surface text-muted border-border hover:border-sage hover:text-foreground"
                    }`}
                  >
                    {checked ? "✓ " : "○ "}
                    {obs.label}
                  </button>
                );
              })}
            </div>
          </div>

          {/* 4. Sumber Air, Kondisi Ruangan, Heater, Dikejar */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label htmlFor="t4-water" className={LABEL_CLASS}>
                Sumber Air Terakhir
              </label>
              <select
                id="t4-water"
                value={waterSource}
                onChange={(e) => setWaterSource(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.water_sources.map((w) => (
                  <option key={w.id} value={w.id}>
                    {w.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="t4-room" className={LABEL_CLASS}>
                Kondisi Ruangan
              </label>
              <select
                id="t4-room"
                value={roomCondition}
                onChange={(e) => setRoomCondition(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.room_conditions.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="t4-heater" className={LABEL_CLASS}>
                Memakai Heater?
              </label>
              <select
                id="t4-heater"
                value={hasHeater}
                onChange={(e) => setHasHeater(e.target.value as TriStateString)}
                className={SELECT_CLASS}
              >
                <option value="false">Tidak Memakai Heater</option>
                <option value="true">Ya, Memakai Heater</option>
                <option value="unknown">Tidak Yakin</option>
              </select>
            </div>

            <div>
              <label htmlFor="t4-chased" className={LABEL_CLASS}>
                Dikejar Ikan Lain?
              </label>
              <select
                id="t4-chased"
                value={isChased}
                onChange={(e) => setIsChased(e.target.value as TriStateString)}
                className={SELECT_CLASS}
              >
                <option value="false">Tidak / Sendirian</option>
                <option value="true">Ya, Sering Dikejar</option>
                <option value="unknown">Belum Diamati</option>
              </select>
            </div>
          </div>

          <div className="pt-2 border-t border-divider">
            <button
              type="submit"
              disabled={loading}
              className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-primary-foreground px-7 py-3.5 rounded-xl font-semibold text-sm shadow-theme-sm transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Menelusuri Penyebab..." : "Analisis Penyebab & Solusi"}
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
          title="Menelusuri Akar Kendala (Backward Chaining)..."
          subtitle="Mencocokkan keluhan perilaku dengan observasi kualitas air, sumber air, stabilitas suhu, dan indikasi agresi."
        />
      )}

      {!loading && result && <ConsultationResult result={result} />}

      {!loading && !result && !errorMsg && (
        <EmptyState
          title="Siap Melakukan Diagnosa Kendala"
          description="Pilih keluhan utama ikan dan kondisi akuarium yang terlihat untuk menelusuri penyebab serta langkah mitigasinya."
          onLoadExample={loadDemoPreset}
        />
      )}
    </div>
  );
}