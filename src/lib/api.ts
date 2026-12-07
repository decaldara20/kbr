import { API_BASE_URL } from "./constants";
import type { KBRCatalog, KBRConsultResponse } from "./types";

export async function fetchKBRCatalog(signal?: AbortSignal): Promise<KBRCatalog> {
  const res = await fetch(`${API_BASE_URL}/api/kbr/catalog`, {
    method: "GET",
    signal,
  });

  if (!res.ok) {
    throw new Error(`Catalog fetch failed (HTTP ${res.status})`);
  }

  const data: KBRCatalog = await res.json();
  if (!data?.species?.length) {
    throw new Error("Katalog spesies dari server kosong.");
  }
  return data;
}

export async function postKBRTask<TPayload>(
  endpoint: string,
  payload: TPayload
): Promise<KBRConsultResponse> {
  const res = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`HTTP ${res.status}: ${errText}`);
  }

  return (await res.json()) as KBRConsultResponse;
}