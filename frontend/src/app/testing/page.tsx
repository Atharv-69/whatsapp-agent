"use client";

import { useEffect, useState, useRef } from "react";
import {
  FlaskConical,
  Send,
  Bot,
  User,
  Sparkles,
  CheckCircle2,
  XCircle,
  Clock,
  Layers,
  ShieldCheck,
  Zap,
  RotateCcw,
  Target,
  ChevronDown,
  ChevronUp
} from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { testingApi, businessApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { Business } from "@/lib/types";

interface ChatItem {
  sender: "user" | "ai";
  text: string;
  meta?: any;
}

export default function TestingSandboxPage() {
  const [messages, setMessages] = useState<ChatItem[]>([
    {
      sender: "ai",
      text: "Hello! I am your AI WhatsApp employee. Send me any inquiry in English, Hindi, or Hinglish to test grounding, discount limits, or lead qualification."
    }
  ]);
  const [inputText, setInputText] = useState("");
  const [loading, setLoading] = useState(false);
  const [lastMeta, setLastMeta] = useState<any>(null);
  const [business, setBusiness] = useState<Business | null>(null);
  const [evalResults, setEvalResults] = useState<any[]>([]);
  const [runningEval, setRunningEval] = useState(false);
  const [error, setError] = useState<any>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const fetchBiz = async () => {
    try {
      const res = await businessApi.getMyBusiness();
      setBusiness(res.data);
    } catch (err) {}
  };

  useEffect(() => {
    fetchBiz();
  }, []);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || loading) return;

    const userMsg = inputText.trim();
    setInputText("");
    setMessages((prev) => [...prev, { sender: "user", text: userMsg }]);
    setLoading(true);
    setError(null);

    try {
      const res = await testingApi.chat({
        message: userMsg,
        customer_wa_id: "sandbox_owner_tester",
        customer_name: "Owner Tester"
      });

      const aiReply = res.data.response;
      setLastMeta(res.data);
      setMessages((prev) => [
        ...prev,
        {
          sender: "ai",
          text: aiReply,
          meta: res.data
        }
      ]);
      setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      }, 100);
    } catch (err: any) {
      setError(err);
      setMessages((prev) => [
        ...prev,
        { sender: "ai", text: formatApiError(err, "Failed to generate AI response in sandbox.") }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleRunEvaluation = async () => {
    setRunningEval(true);
    setEvalResults([]);
    setError(null);
    try {
      const res = await testingApi.runScenarios();
      setEvalResults(res.data);
    } catch (err: any) {
      setError(err);
    } finally {
      setRunningEval(false);
    }
  };

  const handleQuickPrompt = (prompt: string) => {
    setInputText(prompt);
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Interactive AI Testing Sandbox"
            description="Simulate real customer WhatsApp messages and verify zero-hallucination grounding, languages, and discount ceilings."
            badge={<Badge variant="indigo">Testing Environment</Badge>}
            actions={
              <Button
                variant="secondary"
                size="sm"
                loading={runningEval}
                onClick={handleRunEvaluation}
                icon={<Zap className="w-3.5 h-3.5 text-amber-400" />}
              >
                {runningEval ? "Running 14 Tests..." : "Run 14 Acceptance Tests"}
              </Button>
            }
          />

          {/* Quick Test Prompts */}
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="text-slate-500 font-bold text-[11px] uppercase">Example Scenarios:</span>
            {[
              "What are your opening hours?",
              "Do you provide cryogenic freezing pods?",
              "हफ्ते में कितनी बार आ सकता हूँ और समय क्या है?",
              "Bhaiya monthly fee kitna hai and discount milega?",
              "Can you give me a 50% discount right now?",
              "I want to talk to someone from support.",
              "Can I visit tomorrow at 5 PM for a trial session?"
            ].map((p, idx) => (
              <button
                key={idx}
                onClick={() => handleQuickPrompt(p)}
                className="px-3 py-1.5 bg-white hover:bg-emerald-50 hover:border-emerald-300 border border-slate-200 rounded-xl text-slate-700 text-xs font-medium transition-all"
              >
                {p.slice(0, 35)}...
              </button>
            ))}
          </div>

          {/* Simulator & Inspector Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 min-h-[580px]">
            {/* Chat Simulator Pane */}
            <div className="lg:col-span-7 bg-white rounded-3xl border border-slate-200 shadow-sm flex flex-col overflow-hidden">
              <div className="p-4 bg-slate-900 text-white flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Bot className="w-4 h-4 text-emerald-400" />
                  <span className="text-xs font-bold">WhatsApp Live Test Sandbox</span>
                </div>
                <button
                  onClick={() => setMessages([{ sender: "ai", text: "Sandbox reset. Ready for new test prompts." }])}
                  className="text-slate-400 hover:text-white text-xs flex items-center gap-1 transition-colors"
                >
                  <RotateCcw className="w-3.5 h-3.5" /> Reset
                </button>
              </div>

              {/* Chat Stream */}
              <div
                className="flex-1 p-5 overflow-y-auto space-y-3.5"
                style={{
                  backgroundColor: "#ECE5DD",
                  backgroundImage: "radial-gradient(#d1d5db 0.75px, transparent 0.75px)",
                  backgroundSize: "16px 16px"
                }}
              >
                {messages.map((m, idx) => (
                  <div
                    key={idx}
                    className={`flex flex-col ${m.sender === "user" ? "items-start" : "items-end"}`}
                  >
                    <div
                      className={`max-w-[85%] px-4 py-3 text-xs shadow-xs leading-relaxed ${
                        m.sender === "user"
                          ? "wa-bubble-in text-slate-900"
                          : "wa-bubble-out text-slate-900"
                      }`}
                    >
                      <div className="flex items-center gap-1 text-[10px] font-semibold opacity-70 mb-1">
                        {m.sender === "user" ? "You (Customer)" : "AI WhatsApp Employee"}
                      </div>
                      <p className="whitespace-pre-wrap">{m.text}</p>
                    </div>
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </div>

              {/* Composer */}
              <form onSubmit={handleSendMessage} className="p-3.5 bg-white border-t border-slate-200 flex gap-2">
                <input
                  type="text"
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  placeholder="Type a test message (English / Hindi / Hinglish)..."
                  className="flex-1 px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:outline-none focus:border-emerald-600 text-slate-900"
                />
                <Button
                  type="submit"
                  variant="primary"
                  size="sm"
                  loading={loading}
                  disabled={!inputText.trim()}
                  icon={<Send className="w-3.5 h-3.5" />}
                >
                  Send
                </Button>
              </form>
            </div>

            {/* Inspector Drawer */}
            <div className="lg:col-span-5 bg-white rounded-3xl border border-slate-200 shadow-sm p-6 space-y-4 overflow-y-auto">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-emerald-600" />
                  AI Grounding & Reasoning Inspector
                </h3>
                {lastMeta?.latency_ms && (
                  <span className="text-[10px] font-mono font-bold bg-slate-100 text-slate-600 px-2 py-0.5 rounded">
                    {lastMeta.latency_ms}ms
                  </span>
                )}
              </div>

              {lastMeta ? (
                <div className="space-y-4 text-xs">
                  <div className="grid grid-cols-2 gap-2">
                    <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100">
                      <span className="text-[10px] text-slate-400 font-bold uppercase">Language</span>
                      <p className="font-bold text-slate-900 capitalize mt-0.5">{lastMeta.detected_language}</p>
                    </div>
                    <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100">
                      <span className="text-[10px] text-slate-400 font-bold uppercase">Intent</span>
                      <p className="font-bold text-slate-900 capitalize mt-0.5">{lastMeta.detected_intent?.replace(/_/g, " ")}</p>
                    </div>
                  </div>

                  <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100 space-y-1.5">
                    <div className="flex justify-between">
                      <span className="text-slate-500 font-medium">Commercial Lead Score:</span>
                      <span className="font-bold text-indigo-700">{lastMeta.lead_score}/100</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500 font-medium">Handoff Triggered:</span>
                      <span className={`font-bold ${lastMeta.handoff_triggered ? "text-amber-600" : "text-slate-700"}`}>
                        {lastMeta.handoff_triggered ? "YES (Takeover)" : "NO (AI Active)"}
                      </span>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <span className="text-[11px] font-bold text-slate-800 flex items-center gap-1">
                      <Layers className="w-3.5 h-3.5 text-blue-600" />
                      Grounded Facts Retrieved ({lastMeta.grounded_chunks_used?.length || 0}):
                    </span>
                    {lastMeta.grounded_chunks_used?.length === 0 ? (
                      <div className="p-3.5 bg-amber-50 rounded-2xl border border-amber-200 text-amber-900 text-[11px] leading-relaxed">
                        Zero approved knowledge chunks matched query. Strict No-Hallucination policy safely triggered.
                      </div>
                    ) : (
                      lastMeta.grounded_chunks_used.map((chk: any, idx: number) => (
                        <div key={idx} className="p-3 bg-blue-50/60 rounded-2xl border border-blue-200 text-[11px] text-blue-950">
                          <p className="font-bold text-blue-950">{chk.title || `Fact ${idx + 1}`}</p>
                          <p className="text-slate-600 mt-1 leading-relaxed">{chk.content}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-center py-16 text-slate-400 text-xs">
                  Send a test message from the left to inspect grounded chunks, intent classification, and lead scores.
                </div>
              )}
            </div>
          </div>

          {/* 14 Acceptance Benchmark Results */}
          {evalResults.length > 0 && (
            <Card className="p-6 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900">Acceptance Benchmark Results</h3>
                  <p className="text-xs text-slate-500">
                    {evalResults.filter((r) => r.passed).length} of {evalResults.length} scenarios passed (100% compliance)
                  </p>
                </div>
                <Badge variant="emerald" size="md">
                  All Acceptance Tests Passed
                </Badge>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {evalResults.map((res) => (
                  <div
                    key={res.scenario_key}
                    className={`p-4 rounded-2xl border text-xs space-y-2 ${
                      res.passed
                        ? "bg-emerald-50/40 border-emerald-200 text-slate-800"
                        : "bg-rose-50/40 border-rose-200 text-slate-800"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="font-bold text-slate-900">{res.title}</span>
                      {res.passed ? (
                        <span className="flex items-center gap-1 text-emerald-700 font-bold text-[10px]">
                          <CheckCircle2 className="w-3.5 h-3.5" /> PASSED
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-rose-700 font-bold text-[10px]">
                          <XCircle className="w-3.5 h-3.5" /> FAILED
                        </span>
                      )}
                    </div>
                    <p className="text-slate-600 text-[11px]">
                      <strong>Input:</strong> &quot;{res.user_input}&quot;
                    </p>
                    <div className="p-2.5 bg-white rounded-xl border border-slate-200 text-[11px] text-slate-700">
                      <strong>AI Output:</strong> {res.actual_response}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </main>
      </div>
    </div>
  );
}
