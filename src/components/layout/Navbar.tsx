"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { TASK_ROUTES } from "@/lib/constants";
import ThemeToggle from "@/components/ui/ThemeToggle";

export default function Navbar() {
  const pathname = usePathname();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  return (
    <header className="sticky top-3 sm:top-4 z-50 w-full px-4 sm:px-6 pointer-events-none">
      <nav
        aria-label="Navigasi Utama"
        className="max-w-6xl mx-auto rounded-2xl sm:rounded-full bg-surface/90 backdrop-blur-md border border-border/90 shadow-theme-md px-4 sm:px-5 py-2.5 flex items-center justify-between gap-3 pointer-events-auto transition-shadow"
      >
        <Link
          href="/"
          onClick={() => setIsMobileMenuOpen(false)}
          className="flex items-center gap-2.5 group shrink-0 select-none"
        >
          <div className="w-8 h-8 rounded-xl sm:rounded-full bg-primary text-primary-foreground flex items-center justify-center shadow-theme-sm group-hover:bg-accent group-hover:text-accent-foreground transition-colors duration-200">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              strokeWidth={2.2}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M2 12c2.5-4 6.5-6 11-6 3.5 0 6.5 1.5 9 4-2.5 2.5-5.5 4-9 4-4.5 0-8.5-2-11-6Zm0 0 3.5-3.5M2 12l3.5 3.5"
              />
            </svg>
          </div>
          <span className="text-sm sm:text-base font-extrabold tracking-tight text-primary whitespace-nowrap">
            DiNalar<span className="text-accent">.Aquaria</span>
          </span>
        </Link>

        {/* Desktop Nav Links */}
        <div className="hidden lg:flex items-center gap-1">
          <Link
            href="/"
            className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-all duration-200 ${
              pathname === "/"
                ? "bg-primary-soft text-primary"
                : "text-muted hover:text-primary hover:bg-surface-subtle"
            }`}
          >
            Beranda
          </Link>
          {TASK_ROUTES.map((route) => {
            const active = pathname === route.href;
            return (
              <Link
                key={route.id}
                href={route.href}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all duration-200 ${
                  active
                    ? "bg-primary text-primary-foreground shadow-theme-sm"
                    : "text-muted hover:text-primary hover:bg-surface-subtle"
                }`}
              >
                {route.shortTitle}
              </Link>
            );
          })}
        </div>

        {/* Right Controls: Theme Toggle (selalu terlihat di Desktop & Mobile) + Mobile Menu Button */}
        <div className="flex items-center gap-2 shrink-0">
          <ThemeToggle />

          <button
            type="button"
            onClick={() => setIsMobileMenuOpen((prev) => !prev)}
            className="lg:hidden inline-flex items-center justify-center w-9 h-9 rounded-xl text-primary bg-surface-subtle hover:bg-primary-soft border border-border transition-colors cursor-pointer"
            aria-label="Toggle Menu Navigasi"
            aria-expanded={isMobileMenuOpen}
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d={
                  isMobileMenuOpen
                    ? "M6 18L18 6M6 6l12 12"
                    : "M4 6h16M4 12h16M4 18h16"
                }
              />
            </svg>
          </button>
        </div>
      </nav>

      {/* Mobile Dropdown Menu */}
      {isMobileMenuOpen && (
        <div className="animate-dropdown-in lg:hidden mt-2 max-w-6xl mx-auto rounded-2xl bg-surface-elevated border border-border p-2.5 space-y-1 shadow-theme-lg pointer-events-auto">
          <Link
            href="/"
            onClick={() => setIsMobileMenuOpen(false)}
            className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-colors ${
              pathname === "/"
                ? "bg-primary-soft text-primary"
                : "text-muted hover:bg-surface-subtle hover:text-primary"
            }`}
          >
            <span>Beranda</span>
          </Link>
          {TASK_ROUTES.map((route) => {
            const active = pathname === route.href;
            return (
              <Link
                key={route.id}
                href={route.href}
                onClick={() => setIsMobileMenuOpen(false)}
                className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-colors ${
                  active
                    ? "bg-primary text-primary-foreground"
                    : "text-foreground/90 hover:bg-primary-soft/60 hover:text-primary"
                }`}
              >
                <span>
                  {route.badge} • {route.shortTitle}
                </span>
                <svg
                  className="w-3.5 h-3.5 opacity-70"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="m9 5 7 7-7 7"
                  />
                </svg>
              </Link>
            );
          })}
        </div>
      )}
    </header>
  );
}