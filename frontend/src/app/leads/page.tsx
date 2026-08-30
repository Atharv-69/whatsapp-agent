"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Target, Flame, DollarSign, MapPin, Clock, MessageSquare, Check, X, ArrowUpRight, Sparkles } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { leadsApi, businessApi } from "@/lib/api";
import { Lead, Business } from "@/lib/types";
import clsx from "clsx";

export default function LeadsPage() {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>("ALL");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  const fetchLeads = async () => {
    try {
      setLoading(true);
      setError(null);
      const [leadsRes, bizRes] = await Promise.all([
        leadsApi.list(),
        businessApi.getMyBusiness()
      ]);
      setLeads(leadsRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error fetching leads", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, []);

  const handleUpdateStatus = async (leadId: string, status: string) => {
    try {
      await leadsApi.update(leadId, { status });
      setLeads((prev) => prev.map((l) => (l.id === leadId ? { ...l, status } : l)));
    } catch (err: any) {
      setError(err);
    }
  };

  const filteredLeads = leads.filter((l) => {
    if (filterStatus === "HIGH" && l.status !== "high_intent_lead") return false;
    if (filterStatus === "QUALIFIED" && l.status !== "qualified_lead") return false;
    if (filterStatus === "CONVERTED" && l.status !== "converted") return false;
    return true;
  });

  const getScoreBadgeVariant = (score: number) => {
    if (score >= 80) return "amber";
    if (score >= 50) return "indigo";
    return "slate";
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchLeads} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Leads & Sales Opportunities"
            description="Autonomous commercial intent detection, extracted buyer qualification data, and 0-100 scores."
            badge={<Badge variant="indigo">{leads.length} Captured</Badge>}
            actions={
              <div className="flex rounded-xl bg-slate-200/70 p-1 text-xs font-semibold text-slate-600">
                <button
                  onClick={() => setFilterStatus("ALL")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    filterStatus === "ALL" ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  All ({leads.length})
                </button>
                <button
                  onClick={() => setFilterStatus("HIGH")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    filterStatus === "HIGH" ? "bg-white text-amber-800 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  High Intent ({leads.filter((l) => l.status === "high_intent_lead").length})
                </button>
                <button
                  onClick={() => setFilterStatus("QUALIFIED")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    filterStatus === "QUALIFIED" ? "bg-white text-indigo-800 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  Qualified ({leads.filter((l) => l.status === "qualified_lead").length})
                </button>
                <button
                  onClick={() => setFilterStatus("CONVERTED")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    filterStatus === "CONVERTED" ? "bg-white text-emerald-800 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  Converted ({leads.filter((l) => l.status === "converted").length})
                </button>
              </div>
            }
          />

          {/* Leads Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {loading ? (
              Array.from({ length: 3 }).map((_, i) => <CardSkeleton key={i} />)
            ) : filteredLeads.length === 0 ? (
              <div className="col-span-full">
                <EmptyState
                  icon={<Target className="w-6 h-6" />}
                  title="No leads in this category"
                  description="Once customers start asking about pricing, memberships, or bookings on WhatsApp, qualified leads will appear here."
                  action={
                    <Link href="/testing">
                      <Button variant="primary" size="sm" icon={<Sparkles className="w-3.5 h-3.5" />}>
                        Simulate Commercial Inquiry
                      </Button>
                    </Link>
                  }
                />
              </div>
            ) : (
              filteredLeads.map((lead) => (
                <Card key={lead.id} className="flex flex-col justify-between hover:shadow-md transition-shadow">
                  <div className="p-5 space-y-4">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h3 className="font-bold text-slate-900 text-sm">{lead.customer?.name || "WhatsApp Buyer"}</h3>
                        <p className="text-xs text-slate-500 font-mono mt-0.5">{lead.customer?.wa_id}</p>
                      </div>
                      <Badge variant={getScoreBadgeVariant(lead.score)} size="sm">
                        Score: {lead.score}/100
                      </Badge>
                    </div>

                    <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100 space-y-1.5 text-xs">
                      <span className="text-[11px] font-bold text-slate-700">Requirement / Intent:</span>
                      <p className="text-slate-600 text-[11px] leading-relaxed">
                        {lead.requirement_summary || "Commercial product / service inquiry"}
                      </p>
                    </div>

                    <div className="grid grid-cols-2 gap-2 text-xs text-slate-600">
                      {lead.estimated_budget && (
                        <div className="flex items-center gap-1.5 p-2 bg-slate-50 rounded-xl border border-slate-100 truncate">
                          <DollarSign className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                          <span className="truncate text-[11px]">{lead.estimated_budget}</span>
                        </div>
                      )}
                      {lead.preferred_location && (
                        <div className="flex items-center gap-1.5 p-2 bg-slate-50 rounded-xl border border-slate-100 truncate">
                          <MapPin className="w-3.5 h-3.5 text-blue-600 flex-shrink-0" />
                          <span className="truncate text-[11px]">{lead.preferred_location}</span>
                        </div>
                      )}
                      {lead.timeline && (
                        <div className="flex items-center gap-1.5 p-2 bg-slate-50 rounded-xl border border-slate-100 col-span-2 truncate">
                          <Clock className="w-3.5 h-3.5 text-amber-600 flex-shrink-0" />
                          <span className="truncate text-[11px]">Timeline: {lead.timeline}</span>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Footer Actions */}
                  <div className="p-4 bg-slate-50/70 border-t border-slate-100 flex items-center justify-between gap-2">
                    <select
                      value={lead.status}
                      onChange={(e) => handleUpdateStatus(lead.id, e.target.value)}
                      className="px-3 py-1.5 bg-white border border-slate-200 rounded-xl text-xs font-semibold text-slate-700 focus:outline-none focus:border-emerald-600"
                    >
                      <option value="potential_lead">Potential Lead</option>
                      <option value="qualified_lead">Qualified Lead</option>
                      <option value="high_intent_lead">High Intent Lead</option>
                      <option value="converted">Mark Converted</option>
                      <option value="lost">Lost</option>
                    </select>

                    <Link href={`/conversations`}>
                      <Button variant="outline" size="xs" icon={<MessageSquare className="w-3.5 h-3.5" />}>
                        Chat
                      </Button>
                    </Link>
                  </div>
                </Card>
              ))
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
