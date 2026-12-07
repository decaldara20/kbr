import Link from "next/link";
import { TASK_ROUTES } from "@/lib/constants";

export default function Footer() {
  return (
    <footer className="relative z-10 w-full mt-auto border-t border-border bg-surface/85 backdrop-blur-sm">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div>
            <p className="font-extrabold text-sm text-primary tracking-tight">
              DiNalar<span className="text-accent">.Aquaria</span> • Knowledge-Based Reasoning
            </p>
            <p className="text-muted text-xs mt-1">
              Kunto Rossindu Hidayatullah &amp; Bagus Muhammad Razan Wahyudi
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
            {TASK_ROUTES.map((route) => (
              <Link
                key={route.id}
                href={route.href}
                className="text-xs font-medium text-muted hover:text-accent transition-colors"
              >
                {route.shortTitle}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
}