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
import { INPUT_CLASS, LABEL_CLASS, SELECT_CLASS, TASK_ROUTES } from "@/lib/constants";
import type { GrowthStage, Task1InhabitantInput, Task1Payload } from "@/lib/types";

const META = TASK_ROUTES[0];

export default function EcoIdealPage() {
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

  // State Task 1 (Identik dengan kontrak baseline)
  const [inhabitants, setInhabitants] = useState<Task1InhabitantInput[]>([
    { species_id: "Channa_marulioides", count: 1, growth_stage: "baby" },
  ]);
  const [panjang, setPanjang] = useState<number>(60);
  const [lebar, setLebar] = useState<number>(30);
  const [tinggi, setTinggi] = useState<number>(35);
  const [filterId, setFilterId] = useState<string>("Filter_Hang_On_Back_HOB");
  const [hardscapes, setHardscapes] = useState<string[]>([
    "Kayu_Rasamala_Driftwood",
  ]);
  const [waterSource, setWaterSource] = useState<string>("Air_PDAM_Endapan");
  const [roomCondition, setRoomCondition] =
    useState<string>("Ruang_Biasa_Sejuk");
  const [lighting, setLighting] = useState<string>("Lampu_LED_Low_10W");
  const [co2, setCo2] = useState<string>("Setup_Tanpa_CO2");
  const [lightHours, setLightHours] = useState<number>(7);
  const [hasShelter, setHasShelter] = useState<boolean>(true);

  const estimatedVolumeL = useMemo(() => {
    return Math.round(((panjang * lebar * tinggi) / 1000) * 10) / 10;
  }, [panjang, lebar, tinggi]);

  function loadDemoPreset() {
    resetResult();
    setInhabitants([
      { species_id: "Channa_marulioides", count: 1, growth_stage: "baby" },
    ]);
    setPanjang(60);
    setLebar(30);
    setTinggi(35);
    setFilterId("Filter_Hang_On_Back_HOB");
    setHardscapes(["Kayu_Rasamala_Driftwood"]);
    setWaterSource("Air_PDAM_Langsung");
    setRoomCondition("Ruang_Biasa_Sejuk");
    setLighting("Lampu_LED_Low_10W");
    setCo2("Setup_Tanpa_CO2");
    setLightHours(7);
    setHasShelter(true);
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const payload: Task1Payload = {
      inhabitants,
      panjang_cm: panjang,
      lebar_cm: lebar,
      tinggi_cm: tinggi,
      filter_id: filterId,
      hardscape_ids: hardscapes,
      water_source_id: waterSource,
      room_condition_id: roomCondition,
      lighting_id: lighting,
      co2_id: co2,
      light_hours_per_day: lightHours,
      has_live_plants_or_shelter: hasShelter,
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
        <form onSubmit={handleSubmit} className="p-6 sm:p-8 space-y-7">
          {/* 1. Spesies + Fase Pertumbuhan + Jumlah */}
          <div>
            <label className={LABEL_CLASS}>
              1. Pilih Spesies Biota, Ukuran Saat Ini, dan Jumlah Ekor
            </label>
            <SpeciesPicker
              speciesList={catalog.species}
              selectedIds={inhabitants.map((i) => i.species_id)}
              onSelect={(spId) => {
                const sp = speciesLookup[spId];
                const defaultStage: GrowthStage =
                  sp && sp.max_size_cm >= 15 ? "baby" : "dewasa";
                setInhabitants((prev) => [
                  ...prev,
                  {
                    species_id: spId,
                    count: sp?.schooling_min || 1,
                    growth_stage: defaultStage,
                  },
                ]);
              }}
            />

            <div className="mt-3 space-y-2.5">
              {inhabitants.map((item) => {
                const sp = speciesLookup[item.species_id];
                return (
                  <div
                    key={item.species_id}
                    className="animate-chip-in p-3.5 rounded-xl bg-surface-subtle border border-border flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <p className="text-sm font-bold text-primary truncate">
                        {sp?.common_name_id || item.species_id}
                      </p>
                      <p className="text-xs text-muted">
                        Dewasa maks. {sp?.max_size_cm ?? "-"} cm • Kawanan ideal ≥{" "}
                        {sp?.schooling_min ?? 1} ekor
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-2 shrink-0">
                      <select
                        value={item.growth_stage}
                        onChange={(e) => {
                          const st = e.target.value as GrowthStage;
                          setInhabitants((prev) =>
                            prev.map((x) =>
                              x.species_id === item.species_id
                                ? { ...x, growth_stage: st }
                                : x
                            )
                          );
                        }}
                        className="bg-input text-foreground text-xs font-semibold px-3 py-2 rounded-lg border border-border focus:border-accent focus:outline-none cursor-pointer"
                      >
                        <option value="baby">
                          Baby (~{sp?.size_baby_cm ?? 5} cm)
                        </option>
                        <option value="remaja">
                          Remaja (~{sp?.size_juvenile_cm ?? 12} cm)
                        </option>
                        <option value="dewasa">
                          Dewasa (~{sp?.max_size_cm ?? 20} cm)
                        </option>
                      </select>

                      <div className="flex items-center gap-1.5">
                        <span className="text-xs text-muted">Jumlah:</span>
                        <input
                          type="number"
                          min={1}
                          max={200}
                          value={item.count}
                          onChange={(e) => {
                            const val = Math.max(1, Number(e.target.value));
                            setInhabitants((prev) =>
                              prev.map((x) =>
                                x.species_id === item.species_id
                                  ? { ...x, count: val }
                                  : x
                              )
                            );
                          }}
                          className="w-16 text-center text-xs font-bold bg-input text-foreground border border-border rounded-lg py-2 focus:border-accent focus:outline-none"
                        />
                      </div>

                      <button
                        type="button"
                        onClick={() =>
                          setInhabitants((prev) =>
                            prev.filter((x) => x.species_id !== item.species_id)
                          )
                        }
                        className="px-2.5 py-2 rounded-lg text-muted hover:text-status-danger hover:bg-status-danger-soft text-xs font-bold cursor-pointer transition-colors"
                        title="Hapus spesies"
                        aria-label={`Hapus ${sp?.common_name_id || item.species_id}`}
                      >
                        ✕
                      </button>
                    </div>
                  </div>
                );
              })}

              {inhabitants.length === 0 && (
                <p className="text-xs text-muted italic px-1">
                  Belum ada spesies dipilih. Tambahkan minimal 1 biota untuk mengevaluasi ekosistem.
                </p>
              )}
            </div>
          </div>

          {/* 2. Dimensi Tangki & Estimasi Volume */}
          <div>
            <p className={LABEL_CLASS}>2. Dimensi Akuarium &amp; Kalkulasi Volume Air</p>
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 p-4 rounded-xl bg-surface-subtle border border-border">
              <div>
                <label htmlFor="t1-panjang" className={LABEL_CLASS}>
                  Panjang Tangki (cm)
                </label>
                <input
                  id="t1-panjang"
                  type="number"
                  min={10}
                  value={panjang}
                  onChange={(e) => setPanjang(Number(e.target.value))}
                  className={INPUT_CLASS}
                />
              </div>
              <div>
                <label htmlFor="t1-lebar" className={LABEL_CLASS}>
                  Lebar Tangki (cm)
                </label>
                <input
                  id="t1-lebar"
                  type="number"
                  min={10}
                  value={lebar}
                  onChange={(e) => setLebar(Number(e.target.value))}
                  className={INPUT_CLASS}
                />
              </div>
              <div>
                <label htmlFor="t1-tinggi" className={LABEL_CLASS}>
                  Tinggi Tangki (cm)
                </label>
                <input
                  id="t1-tinggi"
                  type="number"
                  min={10}
                  value={tinggi}
                  onChange={(e) => setTinggi(Number(e.target.value))}
                  className={INPUT_CLASS}
                />
              </div>
              <div className="flex flex-col justify-center bg-primary-soft/75 rounded-xl p-3.5 border border-primary/20">
                <span className="text-[11px] font-semibold text-primary">
                  Estimasi Volume Air
                </span>
                <span className="text-xl font-extrabold text-primary mt-0.5 tabular-nums">
                  {estimatedVolumeL} Liter
                </span>
              </div>
            </div>
          </div>

          {/* 3. Filter, Sumber Air, Kondisi Ruangan */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label htmlFor="t1-filter" className={LABEL_CLASS}>
                3. Pengadaan Filter
              </label>
              <select
                id="t1-filter"
                value={filterId}
                onChange={(e) => setFilterId(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.filters.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="t1-water" className={LABEL_CLASS}>
                4. Sumber Air Rumah
              </label>
              <select
                id="t1-water"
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
              <label htmlFor="t1-room" className={LABEL_CLASS}>
                5. Kondisi Suhu Ruangan
              </label>
              <select
                id="t1-room"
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
          </div>

          {/* 4. Hardscape Chips */}
          <div>
            <label className={LABEL_CLASS}>
              6. Dekorasi / Hardscape (Bisa Pilih Lebih dari Satu)
            </label>
            <div className="flex flex-wrap gap-2">
              {catalog.hardscapes.map((h) => {
                const checked = hardscapes.includes(h.id);
                return (
                  <button
                    key={h.id}
                    type="button"
                    onClick={() =>
                      setHardscapes((prev) =>
                        checked ? prev.filter((x) => x !== h.id) : [...prev, h.id]
                      )
                    }
                    className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition-all duration-200 cursor-pointer ${
                      checked
                        ? "bg-accent-soft text-foreground border-accent ring-1 ring-accent/35"
                        : "bg-surface text-muted border-border hover:border-sage hover:text-foreground"
                    }`}
                  >
                    {checked ? "✓ " : "+ "}
                    {h.label}
                  </button>
                );
              })}
            </div>
          </div>

          {/* 5. Lampu, CO2, Durasi Pencahayaan, Tanaman/Shelter */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label htmlFor="t1-lighting" className={LABEL_CLASS}>
                7. Jenis Lampu
              </label>
              <select
                id="t1-lighting"
                value={lighting}
                onChange={(e) => setLighting(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.lighting.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="t1-co2" className={LABEL_CLASS}>
                8. Suplai CO2
              </label>
              <select
                id="t1-co2"
                value={co2}
                onChange={(e) => setCo2(e.target.value)}
                className={SELECT_CLASS}
              >
                {catalog.co2_systems.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label htmlFor="t1-hours" className="text-xs font-semibold text-muted">
                  9. Durasi Lampu
                </label>
                <span className="text-xs font-mono font-bold px-2 py-0.5 rounded-md bg-primary-soft text-primary tabular-nums">
                  {lightHours} Jam/Hari
                </span>
              </div>
              <input
                id="t1-hours"
                type="range"
                min={0}
                max={24}
                value={lightHours}
                onChange={(e) => setLightHours(Number(e.target.value))}
                className="aquaria-range w-full mt-2.5"
              />
              <div className="flex justify-between text-[10px] text-muted mt-1 font-mono">
                <span>0j</span>
                <span>12j</span>
                <span>24j</span>
              </div>
            </div>

            <div className="flex items-end">
              <label className="flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl bg-surface-subtle border border-border hover:border-sage transition-colors cursor-pointer w-full">
                <input
                  type="checkbox"
                  checked={hasShelter}
                  onChange={(e) => setHasShelter(e.target.checked)}
                  className="w-4 h-4 accent-primary rounded"
                />
                <span className="text-xs font-semibold text-foreground">
                  Ada Tanaman / Goa Shelter
                </span>
              </label>
            </div>
          </div>

          <div className="pt-2 border-t border-divider flex flex-wrap items-center gap-3">
            <button
              type="submit"
              disabled={loading || inhabitants.length === 0}
              className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-primary-foreground px-7 py-3.5 rounded-xl font-semibold text-sm shadow-theme-sm transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Mengevaluasi Ekosistem..." : "Evaluasi Rencana Akuarium"}
            </button>
          </div>
        </form>
      </div>

      {/* Error Box */}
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
          title="Mengevaluasi Rencana Ekosistem..."
          subtitle="Menghitung kecocokan volume dual-horizon (fase saat ini & dewasa), beban biologis, filtrasi, serta kompatibilitas antarspesies."
        />
      )}

      {!loading && result && <ConsultationResult result={result} />}

      {!loading && !result && !errorMsg && (
        <EmptyState
          title="Siap Mengevaluasi Rencana Akuarium Anda"
          description="Lengkapi spesies biota, dimensi tangki, filter, dan kondisi air di atas, lalu tekan tombol Evaluasi Rencana Akuarium."
          onLoadExample={loadDemoPreset}
        />
      )}
    </div>
  );
}