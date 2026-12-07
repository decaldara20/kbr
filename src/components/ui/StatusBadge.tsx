interface StatusBadgeProps {
  status: string;
  label: string;
  size?: "sm" | "md";
}

export default function StatusBadge({
  status,
  label,
  size = "md",
}: StatusBadgeProps) {
  const toneClass =
    status === "BERISIKO_TINGGI"
      ? "bg-status-danger-soft text-status-danger border-status-danger-border"
      : status === "PERLU_PENYESUAIAN" || status === "BUTUH_OBSERVASI_LANJUTAN"
      ? "bg-status-warning-soft text-status-warning border-status-warning-border"
      : status === "INFO"
      ? "bg-status-info-soft text-status-info border-status-info-border"
      : "bg-status-good-soft text-status-good border-status-good-border";

  const dotClass =
    status === "BERISIKO_TINGGI"
      ? "bg-status-danger"
      : status === "PERLU_PENYESUAIAN" || status === "BUTUH_OBSERVASI_LANJUTAN"
      ? "bg-status-warning"
      : status === "INFO"
      ? "bg-status-info"
      : "bg-status-good";

  const sizeClass =
    size === "sm" ? "px-2.5 py-0.5 text-[11px]" : "px-3.5 py-1.5 text-xs";

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border font-bold tracking-tight ${toneClass} ${sizeClass}`}
    >
      <span className={`w-2 h-2 rounded-full ${dotClass}`} />
      <span>{label}</span>
    </span>
  );
}