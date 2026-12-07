import Image from "next/image";
import Link from "next/link";
import type { ReactNode } from "react";
import Reveal from "@/components/ui/Reveal";
import { TASK_ROUTES } from "@/lib/constants";
import type { TaskTabId } from "@/lib/types";

const MODULE_ICONS: Record<TaskTabId, ReactNode> = {
  TASK_1: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.9} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6A2.25 2.25 0 0 1 6 3.75h12A2.25 2.25 0 0 1 20.25 6v12A2.25 2.25 0 0 1 18 20.25H6A2.25 2.25 0 0 1 3.75 18V6Zm0 6.75c2.25-1.5 4.5-1.5 6.75 0s4.5 1.5 9.75 0" />
    </svg>
  ),
  TASK_2: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.9} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 3.75c-3.5 4.2-6 7.4-6 10.5a6 6 0 1 0 12 0c0-3.1-2.5-6.3-6-10.5Z" />
    </svg>
  ),
  TASK_3: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.9} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 0 0-2.456 2.456Z" />
    </svg>
  ),
  TASK_4: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.9} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
    </svg>
  ),
  TASK_5: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.9} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12Z" />
    </svg>
  ),
};

export default function HomePage() {
  return (
    <div className="flex-1 flex flex-col">
      {/* Hero Section */}
      <section className="py-10 sm:py-16 px-4 sm:px-6">
        <div className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">
          <Reveal className="lg:col-span-7 text-left">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-surface border border-border text-muted text-xs font-semibold mb-5 shadow-theme-sm">
              <span className="w-2 h-2 rounded-full bg-accent" />
              <span>
                An Intelligent Knowledge-Based Reasoning System for Freshwater Aquarium Ecosystems
              </span>
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-primary leading-[1.15] mb-5">
              Panduan Cerdas Ekosistem Akuarium untuk Pemula
            </h1>

            <p className="text-sm sm:text-base text-muted leading-relaxed mb-7 max-w-2xl">
              Rancang ekosistem akuarium yang sehat, tentukan pakan dan aklimatisasi yang tepat, hingga diagnosa kendala ikan{" "}
              <strong className="text-foreground font-semibold">
                tanpa memerlukan pH meter, termometer, maupun test kit
              </strong>
              . Mendukung evaluasi fase pertumbuhan ikan (<em>Baby, Remaja, Dewasa</em>).
            </p>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
              <a
                href="#modul-konsultasi"
                className="bg-primary hover:bg-primary-hover text-primary-foreground px-6 py-3.5 rounded-xl font-semibold text-sm shadow-theme-md transition-all duration-200 hover:-translate-y-0.5 inline-flex items-center justify-center gap-2"
              >
                <span>Pilih Modul Konsultasi</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                </svg>
              </a>

              <Link
                href="/eco_ideal"
                className="bg-surface hover:bg-accent-soft text-primary hover:text-accent border border-border hover:border-accent/50 px-6 py-3.5 rounded-xl font-semibold text-sm transition-all duration-200 inline-flex items-center justify-center gap-2"
              >
                <span>Mulai dari Ekosistem Ideal</span>
              </Link>
            </div>
          </Reveal>

          {/* Hero Image Card (/depan.JPG) */}
          <Reveal delay={140} className="lg:col-span-5 flex justify-center lg:justify-end">
            <div className="relative group w-full max-w-md">
              <div
                className="absolute -inset-2 rounded-3xl bg-gradient-to-tr from-primary/25 via-accent/25 to-sage/25 blur-2xl opacity-70 group-hover:opacity-95 transition duration-500"
                aria-hidden="true"
              />

              <div className="relative rounded-2xl bg-panel-dark-bg p-1.5 border border-panel-dark-border shadow-theme-lg transition-all duration-500 group-hover:border-accent group-hover:-translate-y-1">
                <div className="relative overflow-hidden rounded-xl border border-panel-dark-border">
                  <Image
                    src="/depan.JPG"
                    alt="Tampilan Depan Akuarium DiNalar.Aquaria"
                    width={800}
                    height={600}
                    priority
                    className="w-full h-auto object-cover block transition-transform duration-700 ease-out group-hover:scale-105"
                  />

                  <div
                    className="absolute inset-0 bg-gradient-to-t from-panel-dark-bg/75 via-transparent to-transparent opacity-70 pointer-events-none"
                    aria-hidden="true"
                  />

                  <div className="absolute bottom-3 right-3 flex items-center gap-1.5 px-3 py-1 rounded-full bg-panel-dark-bg/80 backdrop-blur-md border border-panel-dark-border shadow-theme-sm">
                    <span className="w-1.5 h-1.5 rounded-full bg-panel-dark-accent" />
                    <span className="text-[10px] font-mono font-semibold text-panel-dark-fg tracking-wider uppercase">
                      Kunto R. - Bagus M. • 2026
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* 5 Module Navigation Cards */}
      <section id="modul-konsultasi" className="py-10 sm:py-14 px-4 sm:px-6 scroll-mt-20">
        <div className="max-w-6xl mx-auto">
          <Reveal className="mb-8 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
            <div>
              <span className="inline-block text-[11px] font-mono font-bold uppercase tracking-wider text-accent mb-2">
                Lima Modul Penalaran Independen
              </span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-primary tracking-tight">
                Pilih Kebutuhan Konsultasi Akuarium Anda
              </h2>
            </div>
            <p className="text-xs sm:text-sm text-muted max-w-md">
              Setiap modul bekerja secara terpisah dengan basis pengetahuan ontologi dan jejak penalaran akademis yang transparan.
            </p>
          </Reveal>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {TASK_ROUTES.map((mod, idx) => (
              <Reveal key={mod.id} delay={idx * 70}>
                <Link
                  href={mod.href}
                  className="group h-full flex flex-col justify-between rounded-2xl bg-surface border border-border p-6 shadow-theme-sm hover:shadow-theme-lg hover:border-accent/60 hover:-translate-y-1 transition-all duration-300"
                >
                  <div>
                    <div className="flex items-center justify-between gap-3 mb-4">
                      <div className="w-11 h-11 rounded-xl bg-primary-soft text-primary group-hover:bg-primary group-hover:text-primary-foreground flex items-center justify-center transition-colors duration-200">
                        {MODULE_ICONS[mod.id]}
                      </div>
                      <span className="text-[11px] font-mono font-bold uppercase px-2.5 py-1 rounded-md bg-surface-subtle text-muted group-hover:bg-accent-soft group-hover:text-accent transition-colors">
                        {mod.badge}
                      </span>
                    </div>

                    <h3 className="text-lg font-extrabold text-primary group-hover:text-accent transition-colors">
                      {mod.shortTitle}
                    </h3>
                    <p className="text-xs font-medium text-foreground/90 mt-1">
                      {mod.title}
                    </p>
                    <p className="text-xs text-muted mt-2.5 leading-relaxed">
                      {mod.shortDesc}
                    </p>
                  </div>

                  <div className="mt-6 pt-4 border-t border-divider flex items-center justify-between text-xs font-bold text-primary group-hover:text-accent transition-colors">
                    <span>Buka Modul Konsultasi</span>
                    <svg
                      className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-1"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth={2.2}
                      viewBox="0 0 24 24"
                    >
                      <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                    </svg>
                  </div>
                </Link>
              </Reveal>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}