"use client";

import { useId, useMemo, useState } from "react";
import { INPUT_CLASS } from "@/lib/constants";
import type { SpeciesItem } from "@/lib/types";

interface SpeciesPickerProps {
  speciesList: SpeciesItem[];
  selectedIds: string[];
  onSelect: (speciesId: string) => void;
  placeholder?: string;
  singleMode?: boolean;
  onClear?: () => void;
  showClearButton?: boolean;
}

export default function SpeciesPicker({
  speciesList,
  selectedIds,
  onSelect,
  placeholder = "Cari nama ikan atau udang (mis. Channa Maru, Cupang, Neon Tetra, Udang Red Cherry)...",
  singleMode = false,
  onClear,
  showClearButton = false,
}: SpeciesPickerProps) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const listboxId = useId();

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    const pool = singleMode
      ? speciesList
      : speciesList.filter((s) => !selectedIds.includes(s.species_id));

    if (!q) return pool.slice(0, 12);

    return pool
      .filter(
        (s) =>
          s.common_name_id.toLowerCase().includes(q) ||
          s.species_id.toLowerCase().includes(q) ||
          s.family.toLowerCase().includes(q)
      )
      .slice(0, 15);
  }, [query, speciesList, selectedIds, singleMode]);

  return (
    <div className="relative">
      <div className="relative">
        <input
          type="text"
          value={query}
          onFocus={() => setOpen(true)}
          onBlur={() => setTimeout(() => setOpen(false), 180)}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          placeholder={placeholder}
          className={`${INPUT_CLASS} ${showClearButton && onClear ? "pr-16" : "pr-10"}`}
          aria-controls={listboxId}
          aria-expanded={open}
          aria-autocomplete="list"
          role="combobox"
        />

        <div className="absolute inset-y-0 right-2.5 flex items-center gap-1">
          {showClearButton && onClear && selectedIds.length > 0 && (
            <button
              type="button"
              onClick={() => {
                setQuery("");
                onClear();
              }}
              className="p-1 rounded-md text-muted hover:text-status-danger hover:bg-status-danger-soft transition-colors cursor-pointer"
              title="Kosongkan pilihan"
              aria-label="Kosongkan pilihan spesies"
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.2} d="M6 18 18 6M6 6l12 12" />
              </svg>
            </button>
          )}
          <span className="pointer-events-none text-muted px-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M21 21l-4.35-4.35M17 11A6 6 0 1 1 5 11a6 6 0 0 1 12 0Z"
              />
            </svg>
          </span>
        </div>
      </div>

      <div
        id={listboxId}
        role="listbox"
        hidden={!open}
        className={`animate-dropdown-in absolute z-40 mt-1.5 w-full max-h-64 overflow-y-auto rounded-xl bg-surface-elevated border border-border shadow-theme-lg divide-y divide-divider ${
          open ? "block" : "hidden"
        }`}
      >
        {filtered.length > 0 ? (
          filtered.map((sp) => {
            const isSelected = selectedIds.includes(sp.species_id);
            return (
              <button
                key={sp.species_id}
                type="button"
                role="option"
                aria-selected={isSelected}
                onMouseDown={() => {
                  onSelect(sp.species_id);
                  setQuery(singleMode ? sp.common_name_id : "");
                  setOpen(false);
                }}
                className={`w-full text-left px-4 py-2.5 transition-colors flex items-center justify-between gap-2 cursor-pointer ${
                  isSelected
                    ? "bg-accent-soft"
                    : "hover:bg-primary-soft/60"
                }`}
              >
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-primary truncate">
                    {sp.common_name_id}
                  </p>
                  <p className="text-[11px] font-mono text-muted truncate">
                    {sp.species_id.replace(/_/g, " ")} • {sp.family}
                  </p>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  {sp.copper_sensitive && (
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-md bg-status-warning-soft text-status-warning border border-status-warning-border">
                      Peka Tembaga
                    </span>
                  )}
                  <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded-md bg-surface-subtle text-foreground/85 border border-border">
                    maks. {sp.max_size_cm} cm
                  </span>
                </div>
              </button>
            );
          })
        ) : (
          <div className="px-4 py-3 text-xs text-muted">
            Spesies tidak ditemukan. Coba kata kunci lain (mis. Channa, Guppy, Cupang, Udang).
          </div>
        )}
      </div>
    </div>
  );
}