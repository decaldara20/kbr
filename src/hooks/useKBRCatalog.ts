"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { fetchKBRCatalog } from "@/lib/api";
import { FALLBACK_CATALOG } from "@/lib/constants";
import type { KBRCatalog, SpeciesItem } from "@/lib/types";

export function useKBRCatalog() {
  const [catalog, setCatalog] = useState<KBRCatalog>(FALLBACK_CATALOG);
  const [backendConnected, setBackendConnected] = useState<boolean>(false);
  const [catalogLoading, setCatalogLoading] = useState<boolean>(true);

  useEffect(() => {
    const controller = new AbortController();

    async function initCatalog() {
      try {
        const data = await fetchKBRCatalog(controller.signal);
        if (!controller.signal.aborted) {
          setCatalog(data);
          setBackendConnected(true);
        }
      } catch {
        if (!controller.signal.aborted) {
          setBackendConnected(false);
        }
      } finally {
        if (!controller.signal.aborted) {
          setCatalogLoading(false);
        }
      }
    }

    void initCatalog();
    return () => controller.abort();
  }, []);

  const retryCatalog = useCallback(async () => {
    setCatalogLoading(true);
    try {
      const data = await fetchKBRCatalog();
      setCatalog(data);
      setBackendConnected(true);
    } catch {
      setBackendConnected(false);
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  const speciesLookup = useMemo(() => {
    const map: Record<string, SpeciesItem> = {};
    for (const s of catalog.species) {
      map[s.species_id] = s;
    }
    return map;
  }, [catalog.species]);

  return {
    catalog,
    speciesLookup,
    backendConnected,
    setBackendConnected,
    catalogLoading,
    retryCatalog,
  };
}