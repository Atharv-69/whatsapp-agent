import React from "react";
import clsx from "clsx";

export interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: React.ReactNode;
  iconBgColor?: string;
  badge?: React.ReactNode;
  trend?: {
    label: string;
    positive?: boolean;
  };
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  iconBgColor = "bg-emerald-50 text-emerald-600 border-emerald-100",
  badge,
  trend,
}) => {
  return (
    <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm hover:shadow-md transition-shadow duration-200">
      <div className="flex items-center justify-between gap-3 mb-3">
        <span className="text-xs font-semibold text-slate-500 tracking-wide">{title}</span>
        <div className={clsx("w-9 h-9 rounded-xl border flex items-center justify-center flex-shrink-0 shadow-xs", iconBgColor)}>
          {icon}
        </div>
      </div>
      <div className="flex items-baseline justify-between gap-2">
        <p className="text-2xl font-bold text-slate-900 tracking-tight">{value}</p>
        {badge}
      </div>
      {(subtitle || trend) && (
        <div className="mt-2 flex items-center gap-2 text-[11px] text-slate-500">
          {trend && (
            <span className={clsx("font-semibold", trend.positive ? "text-emerald-600" : "text-rose-600")}>
              {trend.label}
            </span>
          )}
          {subtitle && <span>{subtitle}</span>}
        </div>
      )}
    </div>
  );
};
