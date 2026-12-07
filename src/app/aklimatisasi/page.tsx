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
import type { Task2Payload } from "@/lib/types";

const META = TASK_ROUTES[1];

export default function AklimatisasiPage() {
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

  // State Task 2 (Identik dengan kontrak baseline)
  const [speciesIds, setSpeciesIds] = useState<string[]>([
    "Neocaridina_davidi",
    "Poecilia_reticulata",
  ]);
  const [longTravel, setLongTravel] = useState<boolean>(false);
  const [roomCondition, setRoomCondition] =
    useState<string>("Ruang_Biasa_Sejuk");

  function loadDemoPreset() {
    resetResult();
    setSpeciesIds([
      "Neocaridina_davidi",
      "Poecilia_reticulata",
      "Symphysodon_discus",
    ]);
    setLongTravel(true);
    setRoomCondition("Ruang_Ber_AC");
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const payload: Task2Payload = {
      species_ids: speciesIds,
      long_travel_time: longTravel,
      room_condition_id: roomCondition,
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
          {/* 1. Pilih Biota Baru */}
          <div>
            <label className={LABEL_CLASS}>1. Pilih Biota yang Baru Dibeli</label>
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
                    {sp?.osmotic_sensitivity === "high" && (
                      <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-status-warning-soft text-status-warning border border-status-warning-border">
                        Sensitif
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

          {/* 2. Kondisi Ruangan & Durasi Perjalanan */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="t2-room" className={LABEL_CLASS}>
                2. Kondisi Suhu Ruangan Rumah
              </label>
              <select
                id="t2-room"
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

            <div className="flex items-end">
              <label className="flex items-center gap-3 px-4 py-2.5 rounded-xl bg-surface-subtle border border-border hover:border-sage transition-colors cursor-pointer w-full">
                <input
                  type="checkbox"
                  checked={longTravel}
                  onChange={(e) => setLongTravel(e.target.checked)}
                  className="w-4 h-4 accent-primary rounded"
                />
                <span className="text-sm font-medium text-foreground">
                  Lama perjalanan dari toko ikan &gt; 2 jam
                </span>
              </label>
            </div>
          </div>

          <div className="pt-2 border-t border-divider">
            <button
              type="submit"
              disabled={loading || speciesIds.length === 0}
              className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-primary-foreground px-7 py-3.5 rounded-xl font-semibold text-sm shadow-theme-sm transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Menyusun Panduan..." : "Tampilkan Tata Cara Aklimatisasi"}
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
          title="Menyusun Protokol Aklimatisasi..."
          subtitle="Mengevaluasi sensitivitas osmotik setiap spesies, perbedaan suhu ruangan, dan risiko amonia pasca perjalanan."
        />
      )}

      {!loading && result && <ConsultationResult result={result} />}

      {!loading && !result && !errorMsg && (
        <EmptyState
          title="Panduan Aklimatisasi Belum Dibuat"
          description="Pilih biota yang baru dibeli serta kondisi perjalanan dan suhu ruangan Anda untuk mendapatkan langkah adaptasi yang aman."
          onLoadExample={loadDemoPreset}
        />
      )}
    </div>
  );
}