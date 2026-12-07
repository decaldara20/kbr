import Link from "next/link";

interface PageHeaderProps {
  badge: string;
  title: string;
  description: string;
  breadcrumbLabel: string;
  backendConnected: boolean;
  catalogLoading?: boolean;
  onLoadDemo?: () => void;
}

export default function PageHeader({
  badge,
  title,
  description,
  breadcrumbLabel,
  backendConnected,
  catalogLoading = false,
  onLoadDemo,
}: PageHeaderProps) {
  return (
    <div className="mb-6 sm:mb-8">
      {/* Breadcrumb & Live Connection Pill */}
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs text-muted">
          <Link href="/" className="hover:text-accent font-medium transition-colors">
            Beranda
          </Link>
          <span aria-hidden="true">/</span>
          <span className="font-semibold text-primary">{breadcrumbLabel}</span>
        </nav>

        <div
          className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-[11px] font-semibold border ${
            catalogLoading
              ? "bg-surface text-muted border-border"
              : backendConnected
              ? "bg-status-good-soft text-status-good border-status-good-border"
              : "bg-status-warning-soft text-status-warning border-status-warning-border"
          }`}
        >
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              catalogLoading
                ? "bg-sage animate-pulse"
                : backendConnected
                ? "bg-status-good"
                : "bg-status-warning"
            }`}
          />
          <span>
            {catalogLoading
              ? "Menghubungkan KBR..."
              : backendConnected
              ? "Backend KBR Terhubung"
              : "Mode Katalog Fallback"}
          </span>
        </div>
      </div>

      {/* Main Heading & Action */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 pb-6 border-b border-divider">
        <div className="max-w-3xl">
          <span className="inline-block text-[11px] font-mono font-bold uppercase tracking-wider px-2.5 py-1 rounded-md bg-primary-soft text-primary mb-2.5">
            {badge}
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-primary leading-snug">
            {title}
          </h1>
          <p className="text-sm text-muted mt-2 leading-relaxed">{description}</p>
        </div>

        {onLoadDemo && (
          <button
            type="button"
            onClick={onLoadDemo}
            className="self-start md:self-end inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-surface hover:bg-accent-soft text-primary hover:text-accent border border-border hover:border-accent/50 text-xs font-semibold shadow-theme-sm transition-all duration-200 cursor-pointer shrink-0"
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 1 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9Z"
              />
            </svg>
            <span>Isi Contoh Kasus</span>
          </button>
        )}
      </div>
    </div>
  );
}