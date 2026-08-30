"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  MessageSquare,
  Users,
  Target,
  Flame,
  CheckCircle2,
  Clock,
  ArrowUpRight,
  Sparkles,
  Bot,
  HelpCircle,
  CalendarCheck,
  ShieldCheck,
  AlertCircle
} from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { StatCard } from "@/components/ui/StatCard";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { analyticsApi, conversationsApi, businessApi } from "@/lib/api";
import { AnalyticsSummary, Conversation, Business } from "@/lib/types";

export default function DashboardPage() {
  const [stats, setStats] = useState<AnalyticsSummary | null>(null);
  const [recentConvs, setRecentConvs] = useState<Conversation[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [analyticsRes, convsRes, bizRes] = await Promise.all([
        analyticsApi.getSummary(),
        conversationsApi.list({ limit: 6 }),
        businessApi.getMyBusiness()
      ]);
      setStats(analyticsRes.data);
      setRecentConvs(convsRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Failed to load dashboard data", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Good morning";
    if (hour < 17) return "Good afternoon";
    return "Good evening";
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchData} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {/* Error Notification if any */}
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          {/* Top Welcome Card with Status */}
          <div className="bg-gradient-to-r from-slate-900 via-slate-850 to-slate-900 text-white rounded-3xl p-6 shadow-sm border border-slate-800 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 relative overflow-hidden">
            <div className="space-y-2 z-10">
              <div className="flex items-center gap-2">
                <Badge variant="emerald" dot>
                  AI Employee Active
                </Badge>
                <span className="text-xs text-slate-400 font-mono">Meta Cloud v20.0 • Grounded RAG</span>
              </div>
              <h1 className="text-2xl font-extrabold text-white tracking-tight">
                {getGreeting()}, {business?.name || "Business Owner"}
              </h1>
              <p className="text-xs text-slate-300 max-w-xl leading-relaxed">
                Your WhatsApp AI employee is actively assisting customers, capturing qualified commercial leads, and respecting owner discount ceilings.
              </p>
            </div>

            <div className="flex items-center gap-2.5 z-10 flex-shrink-0">
              <Link href="/testing">
                <Button variant="primary" size="sm" icon={<Sparkles className="w-3.5 h-3.5" />}>
                  Test AI Sandbox
                </Button>
              </Link>
              <Link href="/conversations">
                <Button variant="secondary" size="sm" icon={<MessageSquare className="w-3.5 h-3.5" />}>
                  Live Inbox
                </Button>
              </Link>
            </div>
          </div>

          {/* Primary Metric KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {loading ? (
              Array.from({ length: 4 }).map((_, i) => <CardSkeleton key={i} />)
            ) : (
              <>
                <StatCard
                  title="Total Conversations"
                  value={stats?.total_conversations || 0}
                  subtitle={`${stats?.ai_responses_count || 0} AI responses dispatched`}
                  icon={<MessageSquare className="w-4 h-4" />}
                  iconBgColor="bg-emerald-50 text-emerald-600 border-emerald-100"
                />

                <StatCard
                  title="AI Resolution Rate"
                  value={
                    stats?.total_conversations && stats.total_conversations > 0 && stats.ai_resolution_rate_pct !== null && stats.ai_resolution_rate_pct !== undefined
                      ? `${stats.ai_resolution_rate_pct}%`
                      : "N/A"
                  }
                  subtitle={
                    stats?.total_conversations && stats.total_conversations > 0
                      ? `${stats.human_handoffs_count || 0} human takeovers`
                      : "No conversations yet"
                  }
                  icon={<CheckCircle2 className="w-4 h-4" />}
                  iconBgColor="bg-teal-50 text-teal-600 border-teal-100"
                  badge={
                    stats?.total_conversations && stats.total_conversations > 0 ? (
                      <Badge variant="emerald" size="sm">Automated</Badge>
                    ) : (
                      <Badge variant="slate" size="sm">Awaiting Chats</Badge>
                    )
                  }
                />

                <StatCard
                  title="Qualified Leads"
                  value={stats?.qualified_leads_count || 0}
                  subtitle={`${stats?.total_leads_count || 0} total leads captured`}
                  icon={<Target className="w-4 h-4" />}
                  iconBgColor="bg-indigo-50 text-indigo-600 border-indigo-100"
                  badge={<Badge variant="indigo" size="sm">High Intent</Badge>}
                />

                <StatCard
                  title="Visit Enquiries"
                  value={stats?.open_enquiries_count || 0}
                  subtitle="Trial / visit bookings pending"
                  icon={<CalendarCheck className="w-4 h-4" />}
                  iconBgColor="bg-amber-50 text-amber-600 border-amber-100"
                  badge={<Badge variant="amber" size="sm">Action Req</Badge>}
                />
              </>
            )}
          </div>

          {/* Secondary Details Row: Recent Interactions + Language Breakdown */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left 2 Cols: Live Recent Conversations */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <div>
                  <CardTitle>Recent Customer Conversations</CardTitle>
                  <CardDescription>Live WhatsApp threads answered by AI and human team</CardDescription>
                </div>
                <Link href="/conversations">
                  <Button variant="ghost" size="xs" icon={<ArrowUpRight className="w-3.5 h-3.5" />}>
                    View All
                  </Button>
                </Link>
              </CardHeader>

              <CardContent className="p-0">
                {loading ? (
                  <div className="p-5 space-y-3">
                    <div className="h-10 bg-slate-100 rounded-xl animate-pulse" />
                    <div className="h-10 bg-slate-100 rounded-xl animate-pulse" />
                  </div>
                ) : recentConvs.length === 0 ? (
                  <div className="p-8 text-center text-xs text-slate-400">
                    No conversations received yet. Use the <strong>AI Test Sandbox</strong> or send a test webhook to start.
                  </div>
                ) : (
                  <div className="divide-y divide-slate-100">
                    {recentConvs.map((conv) => (
                      <Link
                        key={conv.id}
                        href={`/conversations?id=${conv.id}`}
                        className="p-4 flex items-center justify-between hover:bg-slate-50/80 transition-colors block"
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <div className="w-9 h-9 rounded-full bg-slate-100 text-slate-700 font-bold text-xs flex items-center justify-center border border-slate-200 flex-shrink-0">
                            {conv.customer?.name ? conv.customer.name[0].toUpperCase() : "C"}
                          </div>
                          <div className="min-w-0">
                            <p className="text-xs font-bold text-slate-900 truncate">
                              {conv.customer?.name || conv.customer?.wa_id}
                            </p>
                            <p className="text-[11px] text-slate-500 truncate max-w-md mt-0.5">
                              {conv.last_message?.content || "Conversation active"}
                            </p>
                          </div>
                        </div>

                        <div className="flex items-center gap-3 flex-shrink-0 text-right">
                          <Badge
                            variant={conv.state === "HUMAN_ACTIVE" ? "amber" : "emerald"}
                            size="sm"
                          >
                            {conv.state === "HUMAN_ACTIVE" ? "Human Control" : "AI Handled"}
                          </Badge>
                          <span className="text-[10px] text-slate-400">
                            {new Date(conv.last_message_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                          </span>
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Right Col: Language Distribution & Quality Insights */}
            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Language Distribution</CardTitle>
                  <CardDescription>Auto-detected customer languages</CardDescription>
                </div>
              </CardHeader>

              <CardContent className="space-y-4">
                <div className="space-y-3">
                  {Object.entries(stats?.language_distribution || { English: 60, Hindi: 25, Hinglish: 15 }).map(([lang, count]) => {
                    const total = Math.max(1, Object.values(stats?.language_distribution || {}).reduce((a, b) => a + b, 0));
                    const pct = Math.round(((count as number) / total) * 100) || 0;
                    return (
                      <div key={lang}>
                        <div className="flex justify-between text-xs font-medium mb-1">
                          <span className="text-slate-700 font-semibold">{lang}</span>
                          <span className="text-slate-500 font-mono text-[11px]">{pct}% ({count})</span>
                        </div>
                        <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                          <div
                            className="bg-emerald-500 h-full rounded-full transition-all duration-300"
                            style={{ width: `${Math.max(5, pct)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                  <div className="flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5 text-slate-400" />
                    <span>Average Latency</span>
                  </div>
                  <span className="font-bold text-slate-800 font-mono">
                    {stats?.average_response_latency_ms || 240} ms
                  </span>
                </div>

                <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                  <div className="flex items-center gap-1.5 text-slate-500">
                    <HelpCircle className="w-3.5 h-3.5 text-amber-500" />
                    <span>Open Knowledge Gaps</span>
                  </div>
                  <Link href="/knowledge-gaps">
                    <Badge variant="amber" size="sm">
                      {stats?.knowledge_gaps_count || 0} Review
                    </Badge>
                  </Link>
                </div>
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    </div>
  );
}
