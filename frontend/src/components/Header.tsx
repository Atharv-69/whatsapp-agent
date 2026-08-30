"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { LogOut, Globe, PhoneCall, RefreshCw, UserCheck } from "lucide-react";
import { authApi } from "@/lib/api";
import { Badge } from "@/components/ui/Badge";

interface HeaderProps {
  businessName?: string;
  onRefresh?: () => void;
}

export default function Header({ businessName = "Business", onRefresh }: HeaderProps) {
  const router = useRouter();
  const [userEmail, setUserEmail] = useState<string>("");
  const [userRole, setUserRole] = useState<string>("owner");

  useEffect(() => {
    authApi.getMe()
      .then((res) => {
        setUserEmail(res.data.user.email);
        setUserRole(res.data.role);
      })
      .catch(() => {});
  }, []);

  const handleLogout = () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("token");
      localStorage.removeItem("business_id");
      router.push("/login");
    }
  };

  return (
    <header className="h-16 bg-white border-b border-slate-200/90 px-6 flex items-center justify-between sticky top-0 z-30 shadow-xs">
      <div className="flex items-center gap-4">
        <div>
          <h2 className="text-base font-bold text-slate-900 tracking-tight">
            {businessName}
          </h2>
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span className="flex items-center gap-1 text-emerald-600 font-semibold text-[11px]">
              <PhoneCall className="w-3 h-3" /> WhatsApp Live
            </span>
            <span>•</span>
            <span className="flex items-center gap-1 text-slate-500 text-[11px]">
              <Globe className="w-3 h-3" /> English / Hindi / Hinglish
            </span>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="px-3 py-1.5 text-slate-600 hover:text-slate-900 hover:bg-slate-100 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors border border-slate-200"
            title="Refresh Data"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        )}

        <div className="flex items-center gap-3 pl-3 border-l border-slate-200">
          <div className="text-right hidden sm:block">
            <p className="text-xs font-bold text-slate-900 truncate max-w-[140px]">{userEmail || "Owner"}</p>
            <span className="text-[10px] uppercase font-bold text-emerald-700 bg-emerald-50 px-1.5 py-0.2 rounded border border-emerald-200">
              {userRole}
            </span>
          </div>
          <div className="w-8 h-8 rounded-full bg-emerald-100 text-emerald-900 font-bold text-xs flex items-center justify-center border border-emerald-300">
            {userEmail ? userEmail[0].toUpperCase() : "O"}
          </div>
          <button
            onClick={handleLogout}
            className="p-2 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
            title="Sign Out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
}
