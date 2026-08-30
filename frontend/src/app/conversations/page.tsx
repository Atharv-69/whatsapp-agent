"use client";

import { useEffect, useState, useRef, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import {
  Search,
  UserCheck,
  Bot,
  Send,
  User,
  Clock,
  ShieldAlert,
  Play,
  Pause,
  ThumbsUp,
  ThumbsDown,
  Sparkles,
  Phone,
  Calendar,
  Tag,
  Target,
  FileText,
  AlertCircle
} from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { Skeleton } from "@/components/ui/Skeleton";
import { conversationsApi, businessApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { Conversation, Message, Business } from "@/lib/types";
import clsx from "clsx";

function ConversationsContent() {
  const searchParams = useSearchParams();
  const initialId = searchParams.get("id");

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConv, setSelectedConv] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [replyText, setReplyText] = useState("");
  const [filterState, setFilterState] = useState<string>("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<any>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const fetchConversations = async () => {
    try {
      setLoading(true);
      setError(null);
      const [convsRes, bizRes] = await Promise.all([
        conversationsApi.list({ limit: 100 }),
        businessApi.getMyBusiness()
      ]);
      setConversations(convsRes.data);
      setBusiness(bizRes.data);

      if (convsRes.data.length > 0) {
        const target = initialId
          ? convsRes.data.find((c: Conversation) => c.id === initialId) || convsRes.data[0]
          : convsRes.data[0];
        selectConversation(target.id);
      }
    } catch (err: any) {
      console.error("Error loading conversations", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  const selectConversation = async (convId: string) => {
    try {
      const res = await conversationsApi.getDetail(convId);
      setSelectedConv(res.data);
      setMessages(res.data.messages || []);
      setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      }, 100);
    } catch (err: any) {
      console.error("Error loading conversation detail", err);
      setError(err);
    }
  };

  useEffect(() => {
    fetchConversations();
  }, [initialId]);

  const handleSendHumanReply = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!replyText.trim() || !selectedConv || sending) return;

    setSending(true);
    try {
      const res = await conversationsApi.sendHumanMessage(selectedConv.id, replyText);
      setMessages((prev) => [...prev, res.data]);
      setReplyText("");
      setSelectedConv((prev) => prev ? { ...prev, state: "HUMAN_ACTIVE" } : null);
      setConversations((prev) =>
        prev.map((c) => (c.id === selectedConv.id ? { ...c, state: "HUMAN_ACTIVE" } : c))
      );
      setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      }, 100);
    } catch (err: any) {
      setError(err);
    } finally {
      setSending(false);
    }
  };

  const handleStateToggle = async (targetState: "HUMAN_ACTIVE" | "RESUME_AI") => {
    if (!selectedConv) return;
    try {
      const res = await conversationsApi.updateState(selectedConv.id, targetState);
      setSelectedConv((prev) => prev ? { ...prev, state: res.data.state } : null);
      setConversations((prev) =>
        prev.map((c) => (c.id === selectedConv.id ? { ...c, state: res.data.state } : c))
      );
    } catch (err: any) {
      setError(err);
    }
  };

  const handleFeedback = async (rating: number) => {
    if (!selectedConv) return;
    try {
      await conversationsApi.sendFeedback(selectedConv.id, rating, "Dashboard Review");
      alert(rating === 1 ? "Positive response feedback saved 👍" : "Flagged for AI improvement loop 👎");
    } catch (err: any) {
      setError(err);
    }
  };

  const filteredConversations = conversations.filter((c) => {
    if (filterState === "HUMAN" && c.state !== "HUMAN_ACTIVE") return false;
    if (filterState === "AI" && c.state !== "AI_ACTIVE") return false;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      const name = c.customer?.name?.toLowerCase() || "";
      const wa = c.customer?.wa_id || "";
      const lastMsg = c.last_message?.content?.toLowerCase() || "";
      return name.includes(q) || wa.includes(q) || lastMsg.includes(q);
    }
    return true;
  });

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchConversations} />

        <main className="flex-1 p-4 sm:p-6 overflow-hidden flex flex-col max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} className="mb-4" />}

          {/* 3-Column Professional Inbox Container */}
          <div className="flex-1 bg-white rounded-3xl border border-slate-200/90 shadow-sm overflow-hidden flex flex-col lg:flex-row min-h-[620px]">
            {/* Left Column: Conversation List */}
            <div className="w-full lg:w-80 border-r border-slate-200 flex flex-col bg-slate-50/40">
              <div className="p-3.5 border-b border-slate-200 space-y-2.5">
                <div className="relative">
                  <Search className="w-3.5 h-3.5 absolute left-3 top-3 text-slate-400" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search chats..."
                    className="w-full pl-8 pr-3 py-2 bg-white border border-slate-200 rounded-xl text-xs focus:outline-none focus:border-emerald-600 shadow-xs"
                  />
                </div>

                <div className="flex rounded-lg bg-slate-200/70 p-0.5 text-[11px] font-semibold text-slate-600">
                  <button
                    onClick={() => setFilterState("ALL")}
                    className={clsx(
                      "flex-1 py-1 text-center rounded-md transition-all",
                      filterState === "ALL" ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                    )}
                  >
                    All ({conversations.length})
                  </button>
                  <button
                    onClick={() => setFilterState("AI")}
                    className={clsx(
                      "flex-1 py-1 text-center rounded-md transition-all",
                      filterState === "AI" ? "bg-white text-emerald-700 shadow-xs font-bold" : "hover:text-slate-900"
                    )}
                  >
                    AI Active
                  </button>
                  <button
                    onClick={() => setFilterState("HUMAN")}
                    className={clsx(
                      "flex-1 py-1 text-center rounded-md transition-all",
                      filterState === "HUMAN" ? "bg-white text-amber-800 shadow-xs font-bold" : "hover:text-slate-900"
                    )}
                  >
                    Takeover
                  </button>
                </div>
              </div>

              {/* Scrollable Conversation List */}
              <div className="flex-1 overflow-y-auto divide-y divide-slate-100">
                {loading ? (
                  <div className="p-4 space-y-3">
                    <div className="h-12 bg-slate-200/60 rounded-xl animate-pulse" />
                    <div className="h-12 bg-slate-200/60 rounded-xl animate-pulse" />
                  </div>
                ) : filteredConversations.length === 0 ? (
                  <div className="p-8 text-center text-xs text-slate-400">
                    No conversations found.
                  </div>
                ) : (
                  filteredConversations.map((c) => {
                    const isSelected = selectedConv?.id === c.id;
                    return (
                      <div
                        key={c.id}
                        onClick={() => selectConversation(c.id)}
                        className={clsx(
                          "p-3.5 cursor-pointer transition-all duration-150",
                          isSelected
                            ? "bg-emerald-50/70 border-l-4 border-emerald-600"
                            : "hover:bg-slate-100/60"
                        )}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-xs font-bold text-slate-900 truncate">
                            {c.customer?.name || c.customer?.wa_id}
                          </p>
                          <span className="text-[10px] text-slate-400 font-mono flex-shrink-0">
                            {new Date(c.last_message_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-500 truncate mt-0.5 leading-snug">
                          {c.last_message?.content || "Conversation started"}
                        </p>
                        <div className="flex items-center gap-1.5 mt-2">
                          <Badge
                            variant={c.state === "HUMAN_ACTIVE" ? "amber" : "emerald"}
                            size="sm"
                          >
                            {c.state === "HUMAN_ACTIVE" ? "Human Control" : "AI"}
                          </Badge>
                          {c.customer?.lead_score ? (
                            <Badge variant="indigo" size="sm">
                              Score: {c.customer.lead_score}
                            </Badge>
                          ) : null}
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>

            {/* Middle Column: Chat Thread */}
            {selectedConv ? (
              <div className="flex-1 flex flex-col bg-slate-100 min-w-0 border-r border-slate-200">
                {/* Chat Top Bar */}
                <div className="h-16 bg-white border-b border-slate-200 px-5 flex items-center justify-between shadow-xs">
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-9 h-9 rounded-full bg-emerald-100 text-emerald-800 font-bold text-xs flex items-center justify-center flex-shrink-0">
                      {selectedConv.customer?.name ? selectedConv.customer.name[0].toUpperCase() : "C"}
                    </div>
                    <div className="min-w-0">
                      <h4 className="text-xs font-bold text-slate-900 truncate">
                        {selectedConv.customer?.name || "WhatsApp Customer"}
                      </h4>
                      <p className="text-[10px] text-slate-500 flex items-center gap-1.5 truncate font-mono">
                        <span>{selectedConv.customer?.wa_id}</span>
                        <span>•</span>
                        <span className="capitalize">{selectedConv.customer?.language_preference || "English"}</span>
                      </p>
                    </div>
                  </div>

                  {/* Takeover Control Actions */}
                  <div className="flex items-center gap-2">
                    {selectedConv.state === "HUMAN_ACTIVE" ? (
                      <Button
                        variant="primary"
                        size="xs"
                        onClick={() => handleStateToggle("RESUME_AI")}
                        icon={<Play className="w-3 h-3 fill-current" />}
                      >
                        Resume AI
                      </Button>
                    ) : (
                      <Button
                        variant="outline"
                        size="xs"
                        onClick={() => handleStateToggle("HUMAN_ACTIVE")}
                        icon={<Pause className="w-3 h-3 fill-current" />}
                        className="text-amber-700 hover:bg-amber-50 border-amber-300"
                      >
                        Take Over (Pause AI)
                      </Button>
                    )}

                    <div className="flex items-center gap-1 pl-2 border-l border-slate-200">
                      <button
                        onClick={() => handleFeedback(1)}
                        className="p-1.5 text-slate-400 hover:text-emerald-600 hover:bg-emerald-50 rounded-lg transition-colors"
                        title="Positive AI Answer"
                      >
                        <ThumbsUp className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={() => handleFeedback(-1)}
                        className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
                        title="Flag for AI improvement"
                      >
                        <ThumbsDown className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                </div>

                {/* Escalation Notification */}
                {selectedConv.state === "HUMAN_ACTIVE" && selectedConv.handoff_reason && (
                  <div className="bg-amber-50 border-b border-amber-200/80 px-4 py-2 text-xs text-amber-900 flex items-center gap-2 font-medium">
                    <ShieldAlert className="w-4 h-4 text-amber-600 flex-shrink-0" />
                    <span>
                      <strong>Human Takeover Triggered:</strong> {selectedConv.handoff_reason}
                    </span>
                  </div>
                )}

                {/* Messages Chat Stream */}
                <div
                  className="flex-1 p-5 overflow-y-auto space-y-3.5"
                  style={{
                    backgroundColor: "#ECE5DD",
                    backgroundImage: "radial-gradient(#d1d5db 0.75px, transparent 0.75px)",
                    backgroundSize: "16px 16px"
                  }}
                >
                  {messages.map((m) => {
                    const isCustomer = m.sender_type === "customer";
                    const isAi = m.sender_type === "ai";

                    return (
                      <div
                        key={m.id}
                        className={clsx("flex flex-col", isCustomer ? "items-start" : "items-end")}
                      >
                        <div
                          className={clsx(
                            "max-w-[78%] px-4 py-3 shadow-xs text-xs leading-relaxed",
                            isCustomer
                              ? "wa-bubble-in text-slate-900"
                              : isAi
                              ? "wa-bubble-out text-slate-900"
                              : "wa-bubble-agent text-slate-900"
                          )}
                        >
                          <div className="flex items-center justify-between gap-3 text-[10px] mb-1 font-semibold opacity-75">
                            <span className="flex items-center gap-1">
                              {isCustomer ? (
                                <>
                                  <User className="w-2.5 h-2.5 text-slate-500" /> Customer
                                </>
                              ) : isAi ? (
                                <>
                                  <Bot className="w-2.5 h-2.5 text-emerald-700" /> AI Employee
                                </>
                              ) : (
                                <>
                                  <UserCheck className="w-2.5 h-2.5 text-blue-700" /> Human Agent
                                </>
                              )}
                            </span>
                            {m.ai_latency_ms ? (
                              <span className="text-[9px] text-slate-400 font-mono">{m.ai_latency_ms}ms</span>
                            ) : null}
                          </div>

                          <p className="whitespace-pre-wrap">{m.content}</p>

                          <div className="text-right text-[9px] text-slate-400 mt-1 font-mono">
                            {new Date(m.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                          </div>
                        </div>
                      </div>
                    );
                  })}
                  <div ref={messagesEndRef} />
                </div>

                {/* Reply Composer */}
                <form
                  onSubmit={handleSendHumanReply}
                  className="p-3.5 bg-white border-t border-slate-200 flex items-center gap-2"
                >
                  <input
                    type="text"
                    value={replyText}
                    onChange={(e) => setReplyText(e.target.value)}
                    placeholder="Type human reply to send directly to WhatsApp..."
                    className="flex-1 px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:outline-none focus:border-emerald-600"
                  />
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    loading={sending}
                    disabled={!replyText.trim()}
                    icon={<Send className="w-3.5 h-3.5" />}
                  >
                    Send
                  </Button>
                </form>
              </div>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center p-8 text-center text-slate-400 bg-slate-50">
                <Bot className="w-12 h-12 text-slate-300 mb-2" />
                <p className="text-sm font-bold text-slate-700">Select a Conversation</p>
                <p className="text-xs text-slate-400 max-w-sm mt-1">
                  Choose a chat from the left to view messages, inspect AI grounding, or take over control.
                </p>
              </div>
            )}

            {/* Right Column: Customer & AI Context Summary Drawer */}
            {selectedConv && (
              <div className="w-full lg:w-72 bg-white p-5 space-y-4 overflow-y-auto hidden xl:block">
                <div className="border-b border-slate-100 pb-3">
                  <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">Context & AI Insights</h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">Real-time conversation metadata</p>
                </div>

                {/* Lead Score Badge */}
                <div className="p-3.5 bg-indigo-50/70 border border-indigo-100 rounded-2xl space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-semibold text-indigo-900">Lead Score</span>
                    <Badge variant="indigo" size="sm">
                      {selectedConv.customer?.lead_score || 0}/100
                    </Badge>
                  </div>
                  <div className="w-full bg-indigo-200/60 h-1.5 rounded-full overflow-hidden">
                    <div
                      className="bg-indigo-600 h-full rounded-full transition-all duration-300"
                      style={{ width: `${selectedConv.customer?.lead_score || 0}%` }}
                    />
                  </div>
                  <p className="text-[10px] text-indigo-700 capitalize">
                    Status: {selectedConv.customer?.lead_status?.replace(/_/g, " ") || "General Inquiry"}
                  </p>
                </div>

                {/* Detected Intent */}
                <div className="space-y-1 text-xs">
                  <span className="text-[11px] font-semibold text-slate-500">Detected Intent</span>
                  <p className="p-2 bg-slate-50 rounded-xl border border-slate-100 text-slate-800 font-medium capitalize">
                    {selectedConv.intent?.replace(/_/g, " ") || "General Enquiry"}
                  </p>
                </div>

                {/* AI Summary */}
                <div className="space-y-1 text-xs">
                  <span className="text-[11px] font-semibold text-slate-500">Conversation Summary</span>
                  <p className="p-3 bg-slate-50 rounded-xl border border-slate-100 text-slate-700 text-[11px] leading-relaxed">
                    {selectedConv.summary || "Customer has initiated contact. AI answering inquiries."}
                  </p>
                </div>

                {/* Customer Details */}
                <div className="pt-3 border-t border-slate-100 space-y-2 text-xs">
                  <span className="text-[11px] font-semibold text-slate-500">Customer Details</span>
                  <div className="space-y-1 text-[11px] text-slate-600">
                    <p className="flex justify-between">
                      <span className="text-slate-400">WhatsApp ID:</span>
                      <span className="font-mono font-medium text-slate-800">{selectedConv.customer?.wa_id}</span>
                    </p>
                    <p className="flex justify-between">
                      <span className="text-slate-400">Language:</span>
                      <span className="capitalize font-medium text-slate-800">
                        {selectedConv.customer?.language_preference || "English"}
                      </span>
                    </p>
                    <p className="flex justify-between">
                      <span className="text-slate-400">First Seen:</span>
                      <span className="font-medium text-slate-800">
                        {selectedConv.customer?.first_seen_at ? new Date(selectedConv.customer.first_seen_at).toLocaleDateString() : "Recent"}
                      </span>
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}

export default function ConversationsPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-xs text-slate-500">Loading Live Inbox...</div>}>
      <ConversationsContent />
    </Suspense>
  );
}
