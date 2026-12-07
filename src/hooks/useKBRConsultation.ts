"use client";

import { useCallback, useState } from "react";
import { postKBRTask } from "@/lib/api";
import { API_BASE_URL } from "@/lib/constants";
import type { KBRConsultResponse } from "@/lib/types";

interface UseKBRConsultationOptions {
  onConnectionChange?: (connected: boolean) => void;
}

export function useKBRConsultation(options?: UseKBRConsultationOptions) {
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<KBRConsultResponse | null>(null);

  const executeTask = useCallback(
    async <TPayload,>(endpoint: string, payload: TPayload) => {
      setLoading(true);
      setErrorMsg(null);
      try {
        const data = await postKBRTask<TPayload>(endpoint, payload);
        setResult(data);
        options?.onConnectionChange?.(true);

        setTimeout(() => {
          document
            .getElementById("kbr-output")
            ?.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 120);
      } catch (err) {
        options?.onConnectionChange?.(false);
        setErrorMsg(
          err instanceof Error
            ? `Server KBR belum merespons (${err.message}). Pastikan backend berjalan di ${API_BASE_URL}.`
            : "Terjadi kesalahan koneksi ke server KBR."
        );
      } finally {
        setLoading(false);
      }
    },
    [options]
  );

  const resetResult = useCallback(() => {
    setResult(null);
    setErrorMsg(null);
  }, []);

  return {
    loading,
    errorMsg,
    result,
    executeTask,
    resetResult,
  };
}