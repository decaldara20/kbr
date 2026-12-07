"use client";

import { useTheme } from "@/components/providers/ThemeProvider";

interface ThemeToggleProps {
  className?: string;
}

export default function ThemeToggle({ className = "" }: ThemeToggleProps) {
  const { isDark, toggleTheme } = useTheme();

  const label = isDark ? "Aktifkan tema terang" : "Aktifkan tema gelap";

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={label}
      aria-pressed={isDark}
      title={label}
      className={`group relative inline-flex items-center justify-center w-9 h-9 rounded-xl sm:rounded-full bg-surface-subtle hover:bg-primary-soft text-primary border border-border hover:border-accent/50 active:scale-95 focus:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2 focus-visible:ring-offset-surface transition-all duration-200 cursor-pointer shrink-0 ${className}`}
    >
      {/* Ikon Matahari — Aktif di Light Mode (digerakkan via class dark: agar bebas flicker saat reload) */}
      <svg
        aria-hidden="true"
        className="w-4 h-4 text-primary transition-all duration-300 ease-out rotate-0 scale-100 opacity-100 dark:-rotate-90 dark:scale-0 dark:opacity-0"
        fill="none"
        stroke="currentColor"
        strokeWidth={2}
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M12 3v2.25m6.364.386-1.591 1.591M21 12h-2.25m-.386 6.364-1.591-1.591M12 18.75V21m-4.773-4.227-1.591 1.591M5.25 12H3m4.227-4.773L5.636 5.636M15.75 12a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0Z"
        />
      </svg>

      {/* Ikon Bulan — Aktif di Dark Mode */}
      <svg
        aria-hidden="true"
        className="absolute w-4 h-4 text-accent transition-all duration-300 ease-out rotate-90 scale-0 opacity-0 dark:rotate-0 dark:scale-100 dark:opacity-100"
        fill="none"
        stroke="currentColor"
        strokeWidth={2}
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M21.752 15.002A9.72 9.72 0 0 1 18 15.75c-5.385 0-9.75-4.365-9.75-9.75 0-1.33.266-2.597.748-3.752A9.753 9.753 0 0 0 3 11.25C3 16.635 7.365 21 12.75 21a9.753 9.753 0 0 0 9.002-5.998Z"
        />
      </svg>

      {/* Subtle Hover Tooltip (Desktop) */}
      <span
        role="tooltip"
        className="pointer-events-none hidden sm:block absolute top-full right-0 mt-2.5 px-2.5 py-1 rounded-lg bg-panel-dark-bg text-panel-dark-fg border border-panel-dark-border text-[11px] font-semibold whitespace-nowrap shadow-theme-md opacity-0 translate-y-1 group-hover:opacity-100 group-hover:translate-y-0 group-focus-visible:opacity-100 group-focus-visible:translate-y-0 transition-all duration-200 z-50"
      >
        {label}
      </span>
    </button>
  );
}