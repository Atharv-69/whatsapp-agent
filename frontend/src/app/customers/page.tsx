"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Search, Users, MessageSquare, Phone, Globe, Calendar, ArrowUpRight } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { TableRowSkeleton } from "@/components/ui/Skeleton";
import { customersApi, businessApi } from "@/lib/api";
import { Customer, Business } from "@/lib/types";

export default function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  const fetchCustomers = async () => {
    try {
      setLoading(true);
      setError(null);
      const [custRes, bizRes] = await Promise.all([
        customersApi.list({ search: search || undefined }),
        businessApi.getMyBusiness()
      ]);
      setCustomers(custRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading customers", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCustomers();
  }, [search]);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchCustomers} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Customer CRM Profiles"
            description="Auto-extracted customer identities, language preferences, and lead status."
            badge={<Badge variant="slate">{customers.length} Profiles</Badge>}
            actions={
              <div className="relative w-full sm:w-72">
                <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search by name or WhatsApp ID..."
                  className="w-full pl-9 pr-4 py-2 bg-white border border-slate-200 rounded-xl text-xs focus:outline-none focus:border-emerald-600 shadow-xs"
                />
              </div>
            }
          />

          {/* Customers Table */}
          <Card>
            <CardContent className="p-0">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50/80 border-b border-slate-200 text-slate-500 uppercase tracking-wider text-[10px] font-bold">
                    <tr>
                      <th className="px-5 py-3.5">Customer</th>
                      <th className="px-5 py-3.5">Language</th>
                      <th className="px-5 py-3.5">Lead Status</th>
                      <th className="px-5 py-3.5">Lead Score</th>
                      <th className="px-5 py-3.5">Last Active</th>
                      <th className="px-5 py-3.5 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-700">
                    {loading ? (
                      Array.from({ length: 4 }).map((_, i) => <TableRowSkeleton key={i} columns={6} />)
                    ) : customers.length === 0 ? (
                      <tr>
                        <td colSpan={6} className="px-5 py-12 text-center text-xs text-slate-400">
                          No customer records found.
                        </td>
                      </tr>
                    ) : (
                      customers.map((c) => (
                        <tr key={c.id} className="hover:bg-slate-50/60 transition-colors">
                          <td className="px-5 py-4">
                            <div className="flex items-center gap-3">
                              <div className="w-8 h-8 rounded-full bg-emerald-100 text-emerald-800 font-bold flex items-center justify-center flex-shrink-0">
                                {c.name ? c.name[0].toUpperCase() : "C"}
                              </div>
                              <div>
                                <p className="font-bold text-slate-900">{c.name || "WhatsApp Customer"}</p>
                                <p className="text-[11px] text-slate-500 flex items-center gap-1 font-mono mt-0.5">
                                  <Phone className="w-3 h-3 text-slate-400" /> {c.wa_id}
                                </p>
                              </div>
                            </div>
                          </td>

                          <td className="px-5 py-4">
                            <Badge variant="slate" size="sm">
                              {c.language_preference === "hi" ? "Hindi" : c.language_preference === "hinglish" ? "Hinglish" : "English"}
                            </Badge>
                          </td>

                          <td className="px-5 py-4">
                            <Badge
                              variant={
                                c.lead_status === "high_intent_lead"
                                  ? "amber"
                                  : c.lead_status === "qualified_lead"
                                  ? "indigo"
                                  : "slate"
                              }
                              size="sm"
                            >
                              {c.lead_status.replace(/_/g, " ")}
                            </Badge>
                          </td>

                          <td className="px-5 py-4 font-semibold text-slate-900">
                            <div className="flex items-center gap-2">
                              <span>{c.lead_score}/100</span>
                              <div className="w-14 bg-slate-100 h-1.5 rounded-full overflow-hidden">
                                <div
                                  className={`h-full rounded-full ${
                                    c.lead_score >= 80 ? "bg-amber-500" : c.lead_score >= 50 ? "bg-indigo-500" : "bg-slate-300"
                                  }`}
                                  style={{ width: `${c.lead_score}%` }}
                                />
                              </div>
                            </div>
                          </td>

                          <td className="px-5 py-4 text-slate-500 text-[11px] font-mono">
                            {new Date(c.last_seen_at).toLocaleDateString()}
                          </td>

                          <td className="px-5 py-4 text-right">
                            <Link href={`/conversations`}>
                              <Button variant="outline" size="xs" icon={<MessageSquare className="w-3 h-3" />}>
                                Chat
                              </Button>
                            </Link>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </main>
      </div>
    </div>
  );
}
