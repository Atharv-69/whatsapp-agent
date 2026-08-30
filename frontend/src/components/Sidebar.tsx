"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  MessageSquare,
  Users,
  Target,
  CalendarCheck,
  BookOpen,
  HelpCircle,
  Sliders,
  FlaskConical,
  Settings as SettingsIcon,
  ShieldCheck,
  Bot,
  Zap
} from "lucide-react";
import clsx from "clsx";

interface SidebarProps {
  businessName?: string;
  businessType?: string;
  isDemoMode?: boolean;
}

export default function Sidebar({
  businessName = "Business",
  businessType = "SMB",
  isDemoMode = false
}: SidebarProps) {
  const pathname = usePathname();

  const mainNavigation = [
    { name: "Overview", href: "/", icon: LayoutDashboard },
    { name: "Live Inbox", href: "/conversations", icon: MessageSquare },
    { name: "Leads Pipeline", href: "/leads", icon: Target },
    { name: "Customers", href: "/customers", icon: Users },
    { name: "Enquiries & Visits", href: "/enquiries", icon: CalendarCheck },
    { name: "Knowledge Base", href: "/knowledge", icon: BookOpen },
    { name: "Knowledge Gaps", href: "/knowledge-gaps", icon: HelpCircle },
    { name: "AI Guidance & Rules", href: "/ai-settings", icon: Sliders },
    { name: "AI Test Sandbox", href: "/testing", icon: FlaskConical },
  ];

  const secondaryNavigation = [
    { name: "Team Access", href: "/team", icon: ShieldCheck },
    { name: "WhatsApp & Settings", href: "/settings", icon: SettingsIcon },
  ];

  return (
    <aside className="w-64 bg-slate-900 text-slate-100 flex flex-col flex-shrink-0 min-h-screen border-r border-slate-800 select-none">
      {/* Brand Header */}
      <div className="p-5 flex items-center gap-3 border-b border-slate-800/80">
        <div className="w-9 h-9 rounded-xl bg-emerald-500 flex items-center justify-center text-white shadow-md shadow-emerald-500/20 flex-shrink-0">
          <Bot className="w-5 h-5" />
        </div>
        <div className="overflow-hidden min-w-0">
          <h1 className="font-bold text-sm text-white truncate tracking-tight">
            WhatsApp Assistant
          </h1>
          <p className="text-xs text-emerald-400 font-medium truncate">
            {businessName}
          </p>
        </div>
      </div>

      {/* AI Employee Active Status */}
      <div className="px-3 pt-3">
        <div className="p-3 rounded-xl bg-slate-800/70 border border-slate-700/60 flex items-center justify-between text-xs">
          <div className="flex items-center gap-2">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span className="text-slate-200 font-semibold text-[11px]">AI Employee Active</span>
          </div>
          {isDemoMode ? (
            <span className="text-[9px] uppercase font-bold bg-amber-950/80 text-amber-300 px-1.5 py-0.5 rounded border border-amber-800/70">
              Demo Mode
            </span>
          ) : (
            <span className="text-[9px] uppercase font-bold bg-slate-900 text-slate-300 px-1.5 py-0.5 rounded border border-slate-700">
              {businessType}
            </span>
          )}
        </div>
      </div>

      {/* Main Navigation */}
      <nav className="flex-1 px-3 py-3 space-y-1 overflow-y-auto">
        <p className="px-3 pt-1 pb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
          Operations
        </p>
        {mainNavigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={clsx(
                "flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-medium transition-all duration-150",
                isActive
                  ? "bg-emerald-600 text-white font-semibold shadow-xs"
                  : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
              )}
            >
              <item.icon className={clsx("w-4 h-4 flex-shrink-0", isActive ? "text-white" : "text-slate-400")} />
              <span className="truncate">{item.name}</span>
            </Link>
          );
        })}

        <div className="pt-4">
          <p className="px-3 pt-1 pb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
            Settings & Control
          </p>
          {secondaryNavigation.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.name}
                href={item.href}
                className={clsx(
                  "flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-medium transition-all duration-150",
                  isActive
                    ? "bg-emerald-600 text-white font-semibold shadow-xs"
                    : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
                )}
              >
                <item.icon className={clsx("w-4 h-4 flex-shrink-0", isActive ? "text-white" : "text-slate-400")} />
                <span className="truncate">{item.name}</span>
              </Link>
            );
          })}
        </div>
      </nav>

      {/* Footer Info */}
      <div className="p-4 border-t border-slate-800/80 text-[11px] text-slate-400 flex flex-col gap-1">
        <div className="flex items-center justify-between">
          <span>Meta Cloud API v20.0</span>
          <span className="text-emerald-400 font-semibold">Online</span>
        </div>
        <span className="text-[10px] text-slate-400">Production SaaS • India Edition</span>
      </div>
    </aside>
  );
}
