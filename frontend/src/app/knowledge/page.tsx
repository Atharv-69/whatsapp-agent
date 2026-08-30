"use client";

import { useEffect, useState } from "react";
import {
  BookOpen,
  Plus,
  Globe,
  UploadCloud,
  FileText,
  CheckCircle2,
  XCircle,
  Trash2,
  AlertCircle,
  Sparkles,
  HelpCircle,
  Package,
  Layers,
  ArrowRight
} from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input, Textarea } from "@/components/ui/Input";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { knowledgeApi, businessApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { KnowledgeSource, FAQ, ServiceProduct, Business } from "@/lib/types";
import clsx from "clsx";

export default function KnowledgePage() {
  const [sources, setSources] = useState<KnowledgeSource[]>([]);
  const [faqs, setFaqs] = useState<FAQ[]>([]);
  const [services, setServices] = useState<ServiceProduct[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [activeTab, setActiveTab] = useState<"sources" | "faqs" | "services">("sources");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);

  // Form states
  const [scrapeUrl, setScrapeUrl] = useState("");
  const [scraping, setScraping] = useState(false);
  const [manualTitle, setManualTitle] = useState("");
  const [manualContent, setManualContent] = useState("");
  const [newFaqQ, setNewFaqQ] = useState("");
  const [newFaqA, setNewFaqA] = useState("");
  const [newServiceName, setNewServiceName] = useState("");
  const [newServicePrice, setNewServicePrice] = useState("");
  const [newServiceDesc, setNewServiceDesc] = useState("");

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [srcRes, faqRes, srvRes, bizRes] = await Promise.all([
        knowledgeApi.listSources(),
        knowledgeApi.listFaqs(),
        knowledgeApi.listServices(),
        businessApi.getMyBusiness()
      ]);
      setSources(srcRes.data);
      setFaqs(faqRes.data);
      setServices(srvRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading knowledge", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleScrape = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!scrapeUrl.trim() || scraping) return;
    setScraping(true);
    try {
      await knowledgeApi.scrapeWebsite(scrapeUrl);
      setScrapeUrl("");
      fetchData();
      alert("Website content crawled and staged in the Review Queue below.");
    } catch (err: any) {
      setError(err);
    } finally {
      setScraping(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    formData.append("title", file.name);

    try {
      await knowledgeApi.uploadDocument(formData);
      fetchData();
      alert("Document uploaded and staged in the Review Queue below.");
    } catch (err: any) {
      setError(err);
    }
  };

  const handleApproveSource = async (id: string, status: "approved" | "rejected") => {
    try {
      await knowledgeApi.approveSource(id, status);
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const handleDeleteSource = async (id: string) => {
    if (!confirm("Are you sure you want to delete this knowledge source?")) return;
    try {
      await knowledgeApi.deleteSource(id);
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const handleCreateFaq = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newFaqQ.trim() || !newFaqA.trim()) return;
    try {
      await knowledgeApi.createFaq({ question: newFaqQ, answer: newFaqA });
      setNewFaqQ("");
      setNewFaqA("");
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const handleDeleteFaq = async (id: string) => {
    try {
      await knowledgeApi.deleteFaq(id);
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const handleCreateService = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newServiceName.trim()) return;
    try {
      await knowledgeApi.createService({
        name: newServiceName,
        price_formatted: newServicePrice,
        description: newServiceDesc
      });
      setNewServiceName("");
      setNewServicePrice("");
      setNewServiceDesc("");
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const handleDeleteService = async (id: string) => {
    try {
      await knowledgeApi.deleteService(id);
      fetchData();
    } catch (err: any) {
      setError(err);
    }
  };

  const pendingSources = sources.filter((s) => s.approval_status === "pending_review");
  const approvedSources = sources.filter((s) => s.approval_status === "approved");

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchData} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="Approved Business Knowledge Base"
            description="Authoritative source of truth for the WhatsApp AI assistant. Strict zero-hallucination policy enforced."
            badge={<Badge variant="emerald">{approvedSources.length + faqs.length} Live Items</Badge>}
            actions={
              <div className="flex rounded-xl bg-slate-200/70 p-1 text-xs font-semibold text-slate-600">
                <button
                  onClick={() => setActiveTab("sources")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    activeTab === "sources" ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  Documents & Web ({sources.length})
                </button>
                <button
                  onClick={() => setActiveTab("faqs")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    activeTab === "faqs" ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  FAQs ({faqs.length})
                </button>
                <button
                  onClick={() => setActiveTab("services")}
                  className={clsx(
                    "px-3 py-1.5 rounded-lg transition-all",
                    activeTab === "services" ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                  )}
                >
                  Services & Pricing ({services.length})
                </button>
              </div>
            }
          />

          {activeTab === "sources" && (
            <div className="space-y-6">
              {/* Ingestion Inboxes */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <Card>
                  <CardHeader>
                    <div>
                      <CardTitle className="text-sm flex items-center gap-2">
                        <Globe className="w-4 h-4 text-blue-600" />
                        Crawl Business Website
                      </CardTitle>
                      <CardDescription>
                        Extract clean textual data from your website into the staging review queue.
                      </CardDescription>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <form onSubmit={handleScrape} className="flex gap-2">
                      <input
                        type="url"
                        required
                        value={scrapeUrl}
                        onChange={(e) => setScrapeUrl(e.target.value)}
                        placeholder="https://yourbusiness.com"
                        className="flex-1 px-3.5 py-2 text-xs bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-emerald-600"
                      />
                      <Button variant="secondary" size="sm" loading={scraping} type="submit">
                        Crawl
                      </Button>
                    </form>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <div>
                      <CardTitle className="text-sm flex items-center gap-2">
                        <UploadCloud className="w-4 h-4 text-emerald-600" />
                        Upload Business Files
                      </CardTitle>
                      <CardDescription>
                        Supports PDF, Word DOCX, TXT, and CSV files (price lists, menus, brochures).
                      </CardDescription>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <label className="block w-full cursor-pointer py-2 px-4 bg-slate-50 hover:bg-slate-100/80 border border-dashed border-slate-300 rounded-xl text-center text-xs font-semibold text-slate-600 transition-colors">
                      <span>Click to select and upload document</span>
                      <input
                        type="file"
                        accept=".pdf,.docx,.doc,.txt,.csv,.json"
                        onChange={handleFileUpload}
                        className="hidden"
                      />
                    </label>
                  </CardContent>
                </Card>
              </div>

              {/* Owner Staging Approval Queue */}
              {pendingSources.length > 0 && (
                <div className="bg-amber-50/80 border border-amber-200 rounded-3xl p-6 space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2 text-amber-900 font-bold text-sm">
                      <AlertCircle className="w-4 h-4 text-amber-600" />
                      <span>Owner Staging Approval Queue ({pendingSources.length} Pending Review)</span>
                    </div>
                    <Badge variant="amber">Review Required</Badge>
                  </div>
                  <p className="text-xs text-amber-800 leading-relaxed max-w-3xl">
                    These items were ingested from files or website crawling. Review and approve them before they are used to answer customers on WhatsApp.
                  </p>

                  <div className="divide-y divide-amber-200/60 bg-white rounded-2xl border border-amber-200 overflow-hidden shadow-xs">
                    {pendingSources.map((s) => (
                      <div key={s.id} className="p-4 flex items-center justify-between gap-4">
                        <div>
                          <p className="text-xs font-bold text-slate-900">{s.title}</p>
                          <p className="text-[11px] text-slate-500 mt-0.5">
                            Type: <strong className="capitalize">{s.source_type}</strong> • {s.chunk_count || 1} semantic chunks indexed
                          </p>
                        </div>
                        <div className="flex items-center gap-2 flex-shrink-0">
                          <Button
                            variant="primary"
                            size="xs"
                            onClick={() => handleApproveSource(s.id, "approved")}
                            icon={<CheckCircle2 className="w-3.5 h-3.5" />}
                          >
                            Approve & Activate
                          </Button>
                          <Button
                            variant="ghost"
                            size="xs"
                            onClick={() => handleApproveSource(s.id, "rejected")}
                            className="text-rose-600 hover:bg-rose-50"
                          >
                            Reject
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Approved Sources List */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Active Knowledge Documents ({approvedSources.length})</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  {approvedSources.length === 0 ? (
                    <div className="p-8 text-center text-xs text-slate-400">
                      No approved document sources yet. Upload a document or crawl your website above.
                    </div>
                  ) : (
                    <div className="divide-y divide-slate-100">
                      {approvedSources.map((s) => (
                        <div key={s.id} className="p-4 flex items-center justify-between gap-4 hover:bg-slate-50/50">
                          <div>
                            <p className="text-xs font-bold text-slate-900">{s.title}</p>
                            <p className="text-[11px] text-slate-500 mt-0.5">
                              Source: <strong className="capitalize">{s.source_type}</strong> • {s.chunk_count || 1} indexed chunks
                            </p>
                          </div>
                          <button
                            onClick={() => handleDeleteSource(s.id)}
                            className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg hover:bg-rose-50 transition-colors"
                            title="Delete source"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          )}

          {activeTab === "faqs" && (
            <div className="space-y-6">
              {/* Add FAQ Form */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Add Authoritative FAQ</CardTitle>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleCreateFaq} className="space-y-3">
                    <Input
                      label="Customer Question"
                      required
                      placeholder="e.g. Do you have a certified personal trainer?"
                      value={newFaqQ}
                      onChange={(e) => setNewFaqQ(e.target.value)}
                    />
                    <Textarea
                      label="Approved Business Answer"
                      required
                      rows={2}
                      placeholder="e.g. Yes, we have certified male and female personal trainers available daily."
                      value={newFaqA}
                      onChange={(e) => setNewFaqA(e.target.value)}
                    />
                    <Button variant="primary" size="sm" type="submit" icon={<Plus className="w-3.5 h-3.5" />}>
                      Save & Index FAQ
                    </Button>
                  </form>
                </CardContent>
              </Card>

              {/* FAQs List */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Live Approved FAQs ({faqs.length})</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="divide-y divide-slate-100">
                    {faqs.map((faq) => (
                      <div key={faq.id} className="p-4 flex items-start justify-between gap-4 hover:bg-slate-50/50">
                        <div className="space-y-1">
                          <p className="text-xs font-bold text-slate-900">Q: {faq.question}</p>
                          <p className="text-xs text-slate-600 leading-relaxed">A: {faq.answer}</p>
                        </div>
                        <button
                          onClick={() => handleDeleteFaq(faq.id)}
                          className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg hover:bg-rose-50"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {activeTab === "services" && (
            <div className="space-y-6">
              {/* Add Service */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Add Product or Service Item</CardTitle>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleCreateService} className="space-y-3">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <Input
                        label="Product / Service Name"
                        required
                        placeholder="e.g. Annual Gym Membership / 2BHK Apartment"
                        value={newServiceName}
                        onChange={(e) => setNewServiceName(e.target.value)}
                      />
                      <Input
                        label="Official Price"
                        placeholder="e.g. ₹15,000/year or ₹65 Lakhs"
                        value={newServicePrice}
                        onChange={(e) => setNewServicePrice(e.target.value)}
                      />
                    </div>
                    <Textarea
                      label="Description & Inclusions"
                      rows={2}
                      placeholder="Features, inclusions, terms..."
                      value={newServiceDesc}
                      onChange={(e) => setNewServiceDesc(e.target.value)}
                    />
                    <Button variant="primary" size="sm" type="submit" icon={<Plus className="w-3.5 h-3.5" />}>
                      Save Service Item
                    </Button>
                  </form>
                </CardContent>
              </Card>

              {/* Service Cards Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {services.map((s) => (
                  <Card key={s.id} className="p-5 flex flex-col justify-between">
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <h4 className="font-bold text-slate-900 text-xs">{s.name}</h4>
                        <button onClick={() => handleDeleteService(s.id)} className="text-slate-400 hover:text-rose-600">
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                      <p className="text-xs font-bold text-emerald-700 mt-1">{s.price_formatted || `₹${s.price}`}</p>
                      <p className="text-[11px] text-slate-500 mt-2 leading-relaxed">{s.description || "No description specified"}</p>
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
