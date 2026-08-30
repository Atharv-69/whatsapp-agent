import React from "react";
import clsx from "clsx";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "emerald" | "amber" | "indigo" | "rose" | "slate" | "blue" | "teal";
  size?: "sm" | "md";
  dot?: boolean;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = "slate",
  size = "md",
  dot = false,
  className,
  ...props
}) => {
  const variantStyles = {
    emerald: "bg-emerald-50 text-emerald-700 border-emerald-200/80 dot-bg-emerald-500",
    amber: "bg-amber-50 text-amber-800 border-amber-200/80 dot-bg-amber-500",
    indigo: "bg-indigo-50 text-indigo-700 border-indigo-200/80 dot-bg-indigo-500",
    rose: "bg-rose-50 text-rose-700 border-rose-200/80 dot-bg-rose-500",
    slate: "bg-slate-100 text-slate-700 border-slate-200 dot-bg-slate-400",
    blue: "bg-blue-50 text-blue-700 border-blue-200 dot-bg-blue-500",
    teal: "bg-teal-50 text-teal-700 border-teal-200 dot-bg-teal-500",
  };

  const dotColors = {
    emerald: "bg-emerald-500",
    amber: "bg-amber-500",
    indigo: "bg-indigo-500",
    rose: "bg-rose-500",
    slate: "bg-slate-400",
    blue: "bg-blue-500",
    teal: "bg-teal-500",
  };

  const sizeStyles = {
    sm: "px-2 py-0.5 text-[10px]",
    md: "px-2.5 py-1 text-xs",
  };

  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 font-medium rounded-full border tracking-wide select-none",
        variantStyles[variant],
        sizeStyles[size],
        className
      )}
      {...props}
    >
      {dot && <span className={clsx("w-1.5 h-1.5 rounded-full flex-shrink-0", dotColors[variant])} />}
      {children}
    </span>
  );
};
