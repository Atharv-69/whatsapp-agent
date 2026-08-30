"use client";

import { useEffect, useState } from "react";
import { HelpCircle, CheckCircle2, XCircle, Sparkles, Plus, AlertCircle } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Textarea } from "@/components/ui/Input";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { knowledgeGapsApi, businessApi } from "@/lib/api";
import { KnowledgeGap, Business } from "@/lib/types";

export default function KnowledgeGapsPage() {
  const [gaps, setGaps] = useState<KnowledgeGap[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [selectedGap, setSelectedGap] = useState<KnowledgeGap | null>(null);
  const [answerText, setAnswerText] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  const fetchGaps = async () => {
    try {
      setLoading(true);
      setError(null);
      const [gapRes, bizRes] = await Promise.all([
        knowledgeGapsApi.list("open"),
        businessApi.getMyBusiness()
      ]);
      setGaps(gapRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading knowledge gaps", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGaps();
  }, []);

  const handleResolve = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedGap || !answerText.trim()) return;

    try {
      await knowledgeGapsApi.resolve(selectedGap.id, answerText);
      setSelectedGap(null);
      setAnswerText("");
      fetchGaps();
      alert("Question resolved and indexed into Approved FAQs!");
    } catch (err: any) {
      setError(err);
    }
  };

  const handleIgnore = async (id: string) => {
    try {
      await knowledgeGapsApi.ignore(id);
      fetchGaps();
    } catch (err: any) {
      setError(err);
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchGaps} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Missing Knowledge & Unanswered Queries"
            description="Questions asked by customers that the AI could not answer. Convert them into approved FAQs with 1 click."
            badge={<Badge variant="amber">{gaps.length} Action Items</Badge>}
          />

          {/* Resolve Question Box */}
          {selectedGap && (
            <div className="bg-emerald-50/80 border border-emerald-200 rounded-3xl p-6 shadow-sm space-y-3.5 animate-in fade-in duration-200">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-emerald-950 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-emerald-600" />
                  Resolve Question: &quot;{selectedGap.question_text}&quot;
                </h3>
                <button
                  type="button"
                  onClick={() => setSelectedGap(null)}
                  className="text-slate-400 hover:text-slate-700 text-xs font-semibold"
                >
                  Cancel
                </button>
              </div>

              <form onSubmit={handleResolve} className="space-y-3">
                <Textarea
                  required
                  rows={2}
                  value={answerText}
                  onChange={(e) => setAnswerText(e.target.value)}
                  placeholder="Provide authoritative answer for this question..."
                  className="bg-white border-emerald-300 focus:border-emerald-600"
                />
                <div className="flex justify-end">
                  <Button variant="primary" size="sm" type="submit" icon={<Plus className="w-3.5 h-3.5" />}>
                    Approve & Save to Knowledge Base
                  </Button>
                </div>
              </form>
            </div>
          )}

          {/* Gaps List */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Detected Knowledge Gaps ({gaps.length})</CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              {gaps.length === 0 ? (
                <div className="p-12 text-center text-xs text-slate-400">
                  <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto mb-2 opacity-80" />
                  <p className="font-bold text-slate-800 text-sm">All Customer Questions Covered</p>
                  <p className="text-slate-500 mt-1 max-w-sm mx-auto">
                    Your approved knowledge base has answered all recent customer queries with high confidence.
                  </p>
                </div>
              ) : (
                <div className="divide-y divide-slate-100">
                  {gaps.map((gap) => (
                    <div key={gap.id} className="p-4 flex items-center justify-between gap-4 hover:bg-slate-50/50 transition-colors">
                      <div className="min-w-0">
                        <p className="text-xs font-bold text-slate-900 truncate">
                          &quot;{gap.question_text}&quot;
                        </p>
                        <p className="text-[11px] text-slate-500 mt-0.5 font-medium">
                          Asked <strong className="text-slate-800">{gap.frequency} times</strong> • Last asked: {new Date(gap.last_asked_at).toLocaleString()}
                        </p>
                      </div>

                      <div className="flex items-center gap-2 flex-shrink-0">
                        <Button
                          variant="primary"
                          size="xs"
                          onClick={() => setSelectedGap(gap)}
                          icon={<Plus className="w-3.5 h-3.5" />}
                        >
                          Answer & Approve
                        </Button>
                        <Button
                          variant="ghost"
                          size="xs"
                          onClick={() => handleIgnore(gap.id)}
                        >
                          Ignore
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </main>
      </div>
    </div>
  );
}
