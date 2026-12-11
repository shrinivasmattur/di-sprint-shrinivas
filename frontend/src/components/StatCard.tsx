import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  tone?: "green" | "mint" | "amber" | "rose";
}

const toneClasses: Record<NonNullable<StatCardProps["tone"]>, string> = {
  green: "bg-brand-deep text-white",
  mint: "bg-brand-mint text-brand-deep",
  amber: "bg-amber-100 text-amber-900",
  rose: "bg-rose-100 text-rose-800",
};

export function StatCard({ title, value, subtitle, icon: Icon, tone = "mint" }: StatCardProps) {
  return (
    <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
          <p className="mt-2 text-3xl font-bold tracking-tight text-slate-900">{value}</p>
          {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
        </div>
        <div className={`rounded-xl p-2.5 ${toneClasses[tone]}`}>
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  );
}
