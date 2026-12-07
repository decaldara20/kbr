export type ThemeMode = "light" | "dark";

export const THEME_STORAGE_KEY = "aquakbr-theme";

/**
 * Inline script yang dieksekusi sinkron di <head> sebelum first paint
 * untuk mencegah Flash of Incorrect Theme (FOUC).
 * Default selalu Light Mode jika belum ada preferensi tersimpan.
 */
export const THEME_INIT_SCRIPT = `(function(){try{var s=localStorage.getItem("${THEME_STORAGE_KEY}");var t=s==="dark"?"dark":"light";var r=document.documentElement;if(t==="dark"){r.classList.add("dark");}else{r.classList.remove("dark");}r.dataset.theme=t;r.style.colorScheme=t;}catch(e){document.documentElement.dataset.theme="light";}})();`;

const listeners = new Set<() => void>();
let transitionTimer: ReturnType<typeof setTimeout> | null = null;

function notifyListeners() {
  for (const listener of listeners) {
    listener();
  }
}

export function getThemeServerSnapshot(): ThemeMode {
  return "light";
}

export function getThemeSnapshot(): ThemeMode {
  if (typeof document === "undefined") return "light";
  return document.documentElement.classList.contains("dark") ? "dark" : "light";
}

function applyThemeToDOM(theme: ThemeMode, withTransition: boolean) {
  if (typeof document === "undefined") return;
  const root = document.documentElement;

  const prefersReducedMotion =
    typeof window !== "undefined" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (withTransition && !prefersReducedMotion) {
    root.classList.add("theme-transitioning");
    if (transitionTimer) clearTimeout(transitionTimer);
    transitionTimer = setTimeout(() => {
      root.classList.remove("theme-transitioning");
      transitionTimer = null;
    }, 280);
  }

  root.classList.toggle("dark", theme === "dark");
  root.dataset.theme = theme;
  root.style.colorScheme = theme;
}

export function setThemePreference(theme: ThemeMode) {
  applyThemeToDOM(theme, true);
  try {
    window.localStorage.setItem(THEME_STORAGE_KEY, theme);
  } catch {
    // Abaikan jika browser memblokir akses localStorage (mode privat ketat)
  }
  notifyListeners();
}

export function toggleThemePreference(): ThemeMode {
  const next: ThemeMode = getThemeSnapshot() === "dark" ? "light" : "dark";
  setThemePreference(next);
  return next;
}

export function subscribeTheme(callback: () => void): () => void {
  listeners.add(callback);

  const handleStorage = (event: StorageEvent) => {
    if (event.key !== THEME_STORAGE_KEY) return;
    const synced: ThemeMode = event.newValue === "dark" ? "dark" : "light";
    applyThemeToDOM(synced, true);
    callback();
  };

  if (typeof window !== "undefined") {
    window.addEventListener("storage", handleStorage);
  }

  return () => {
    listeners.delete(callback);
    if (typeof window !== "undefined") {
      window.removeEventListener("storage", handleStorage);
    }
  };
}