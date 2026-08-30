"use client";

import { useEffect, useState } from "react";
import { Calendar, Clock, CheckCircle2, XCircle, AlertCircle, Phone, Sparkles } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { enquiriesApi, businessApi } from "@/lib/api";
import { Enquiry, Business } from "@/lib/types";

export default function EnquiriesPage() {
  const [enquiries, setEnquiries] = useState<Enquiry[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  const fetchEnquiries = async () => {
    try {
      setLoading(true);
      setError(null);
      const [enqRes, bizRes] = await Promise.all([
        enquiriesApi.list(),
        businessApi.getMyBusiness()
      ]);
      setEnquiries(enqRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading enquiries", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEnquiries();
  }, []);

  const handleUpdateStatus = async (id: string, status: "CONFIRMED" | "REJECTED" | "RESCHEDULED") => {
    try {
      await enquiriesApi.update(id, { status });
      setEnquiries((prev) => prev.map((e) => (e.id === id ? { ...e, status } : e)));
    } catch (err: any) {
      setError(err);
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchEnquiries} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Visit & Appointment Enquiries (V1)"
            description="Customer trial sessions, demo visits, site visits, and booking requests requiring owner confirmation."
            badge={<Badge variant="amber">{enquiries.length} Total Bookings</Badge>}
          />

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {loading ? (
              Array.from({ length: 3 }).map((_, i) => <CardSkeleton key={i} />)
            ) : enquiries.length === 0 ? (
              <div className="col-span-full">
                <EmptyState
                  icon={<Calendar className="w-6 h-6" />}
                  title="No visit booking enquiries yet"
                  description="When customers request a trial workout, demo class, or property site visit on WhatsApp, booking requests will appear here for confirmation."
                />
              </div>
            ) : (
              enquiries.map((enq) => (
                <Card key={enq.id} className="p-5 space-y-4 flex flex-col justify-between">
                  <div className="space-y-3.5">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h3 className="font-bold text-slate-900 text-sm">{enq.customer?.name || "Customer"}</h3>
                        <p className="text-xs text-slate-500 font-mono flex items-center gap-1 mt-0.5">
                          <Phone className="w-3 h-3 text-slate-400" /> {enq.customer?.wa_id}
                        </p>
                      </div>
                      <Badge
                        variant={
                          enq.status === "CONFIRMED"
                            ? "emerald"
                            : enq.status === "REJECTED"
                            ? "rose"
                            : "amber"
                        }
                        size="sm"
                      >
                        {enq.status}
                      </Badge>
                    </div>

                    <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100 text-xs space-y-1">
                      <span className="text-[11px] font-bold text-slate-700">Requested Request / Purpose:</span>
                      <p className="text-slate-600 text-[11px] leading-relaxed">{enq.purpose || "Trial visit"}</p>
                    </div>

                    <div className="text-[11px] text-slate-400 flex items-center gap-1.5 font-mono">
                      <Clock className="w-3.5 h-3.5" />
                      <span>{new Date(enq.created_at).toLocaleString()}</span>
                    </div>
                  </div>

                  {/* Actions */}
                  {enq.status === "PENDING" && (
                    <div className="pt-3 border-t border-slate-100 flex items-center gap-2">
                      <Button
                        variant="primary"
                        size="xs"
                        className="flex-1"
                        onClick={() => handleUpdateStatus(enq.id, "CONFIRMED")}
                        icon={<CheckCircle2 className="w-3.5 h-3.5" />}
                      >
                        Confirm
                      </Button>
                      <Button
                        variant="outline"
                        size="xs"
                        onClick={() => handleUpdateStatus(enq.id, "REJECTED")}
                        className="text-rose-600 hover:bg-rose-50 border-slate-200"
                      >
                        Decline
                      </Button>
                    </div>
                  )}
                </Card>
              ))
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
