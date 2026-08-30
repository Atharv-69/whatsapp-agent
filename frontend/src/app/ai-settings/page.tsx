"use client";

import { useEffect, useState } from "react";
import { Sliders, ShieldCheck, Percent, Target, Plus, Trash2, Save, Sparkles, CheckCircle2 } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { rulesApi, leadsApi, businessApi } from "@/lib/api";
import { BusinessRule, Business } from "@/lib/types";

export default function AISettingsPage() {
  const [rules, setRules] = useState<BusinessRule | null>(null);
  const [qualificationFields, setQualificationFields] = useState<any[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<any>(null);

  // New rule inputs
  const [newNeverRule, setNewNeverRule] = useState("");
  const [newFieldKey, setNewFieldKey] = useState("");
  const [newFieldPrompt, setNewFieldPrompt] = useState("");

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [rulesRes, fieldsRes, bizRes] = await Promise.all([
        rulesApi.get(),
        leadsApi.getFields(),
        businessApi.getMyBusiness()
      ]);
      setRules(rulesRes.data);
      setQualificationFields(fieldsRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading AI settings", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleSaveRules = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!rules || saving) return;
    setSaving(true);
    setError(null);
    try {
      await rulesApi.update(rules);
      alert("AI Rules & Guardrails successfully saved!");
    } catch (err: any) {
      setError(err);
    } finally {
      setSaving(false);
    }
  };

  const handleAddNeverRule = () => {
    if (!newNeverRule.trim() || !rules) return;
    setRules({
      ...rules,
      never_rules_json: [...(rules.never_rules_json || []), newNeverRule.trim()]
    });
    setNewNeverRule("");
  };

  const handleRemoveNeverRule = (index: number) => {
    if (!rules) return;
    const updated = [...(rules.never_rules_json || [])];
    updated.splice(index, 1);
    setRules({ ...rules, never_rules_json: updated });
  };

  const handleCreateField = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newFieldKey.trim() || !newFieldPrompt.trim()) return;
    try {
      await leadsApi.createField({
        field_key: newFieldKey.toLowerCase().replace(/\s+/g, "_"),
        question_prompt: newFieldPrompt,
        is_required: true,
        priority: qualificationFields.length + 1
      });
      setNewFieldKey("");
      setNewFieldPrompt("");
      const res = await leadsApi.getFields();
      setQualificationFields(res.data);
    } catch (err: any) {
      setError(err);
    }
  };

  const handleDeleteField = async (id: string) => {
    try {
      await leadsApi.deleteField(id);
      const res = await leadsApi.getFields();
      setQualificationFields(res.data);
    } catch (err: any) {
      setError(err);
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} onRefresh={fetchData} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="AI Guidance, Rules & Guardrails"
            description="Configure personality, discount ceilings, never-rules, and dynamic qualification questions."
            badge={<Badge variant="emerald">Guardrails Active</Badge>}
          />

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left Column: Tone & Discount Engine */}
            <form onSubmit={handleSaveRules} className="space-y-6">
              <Card>
                <CardHeader>
                  <div>
                    <CardTitle className="text-sm flex items-center gap-2">
                      <Sliders className="w-4 h-4 text-emerald-600" />
                      Personality & Language
                    </CardTitle>
                    <CardDescription>How your AI assistant introduces and conducts itself on WhatsApp.</CardDescription>
                  </div>
                </CardHeader>

                <CardContent className="space-y-4">
                  <div className="space-y-1.5">
                    <label className="block text-xs font-semibold text-slate-700">Tone of Voice</label>
                    <select
                      value={rules?.tone || "Professional and Courteous"}
                      onChange={(e) => setRules(rules ? { ...rules, tone: e.target.value } : null)}
                      className="w-full px-3.5 py-2.5 text-xs bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-emerald-600 text-slate-900"
                    >
                      <option value="Professional and Courteous">Professional and Courteous</option>
                      <option value="Warm and Friendly">Warm and Friendly (Hospitality)</option>
                      <option value="Energetic and Motivational">Energetic and Motivational (Gym / Fitness)</option>
                      <option value="Academic and Encouraging">Academic and Encouraging (Coaching / Education)</option>
                      <option value="Direct and Concise">Direct and Concise</option>
                    </select>
                  </div>

                  <div className="space-y-1.5">
                    <label className="block text-xs font-semibold text-slate-700">Supported Languages</label>
                    <p className="text-[11px] text-slate-500 mb-1.5">AI automatically detects customer language from conversation</p>
                    <div className="flex gap-2">
                      {["English", "Hindi (हिन्दी)", "Hinglish"].map((lang) => (
                        <Badge key={lang} variant="emerald" size="sm">
                          {lang}
                        </Badge>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Discount Ceiling Guardrail */}
              <Card>
                <CardHeader>
                  <div>
                    <CardTitle className="text-sm flex items-center gap-2">
                      <Percent className="w-4 h-4 text-amber-600" />
                      Owner Maximum Discount Ceiling
                    </CardTitle>
                    <CardDescription>Hard limit that the AI can NEVER exceed on customer negotiation.</CardDescription>
                  </div>
                  <Badge variant="amber">Hard Rule</Badge>
                </CardHeader>

                <CardContent className="space-y-4">
                  <div>
                    <div className="flex justify-between text-xs font-bold mb-2">
                      <span className="text-slate-700">Maximum Discount Allowed:</span>
                      <span className="text-emerald-700 text-sm">{rules?.max_discount_pct || 10}%</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="40"
                      step="1"
                      value={rules?.max_discount_pct || 10}
                      onChange={(e) => setRules(rules ? { ...rules, max_discount_pct: parseFloat(e.target.value) } : null)}
                      className="w-full accent-emerald-600 h-2 bg-slate-100 rounded-lg cursor-pointer"
                    />
                  </div>
                  <p className="text-[11px] text-slate-500 leading-relaxed">
                    If a customer asks for higher than {rules?.max_discount_pct || 10}%, the AI politely declines and quotes the maximum allowable limit.
                  </p>
                </CardContent>
              </Card>

              {/* Never Rules */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-rose-600" />
                    Mandatory Never Rules (Guardrails)
                  </CardTitle>
                </CardHeader>

                <CardContent className="space-y-3">
                  <div className="space-y-2">
                    {(rules?.never_rules_json || []).map((rule, idx) => (
                      <div key={idx} className="flex items-center justify-between p-2.5 bg-rose-50 rounded-xl border border-rose-200/80 text-xs text-rose-900">
                        <span>• {rule}</span>
                        <button type="button" onClick={() => handleRemoveNeverRule(idx)} className="text-rose-400 hover:text-rose-700 p-1">
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ))}
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={newNeverRule}
                        onChange={(e) => setNewNeverRule(e.target.value)}
                        placeholder="e.g. Never promise delivery outside 5km radius"
                        className="flex-1 px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:outline-none focus:border-emerald-600"
                      />
                      <Button type="button" variant="secondary" size="sm" onClick={handleAddNeverRule}>
                        Add
                      </Button>
                    </div>
                  </div>

                  <Button
                    type="submit"
                    variant="primary"
                    size="md"
                    loading={saving}
                    className="w-full mt-3"
                    icon={<Save className="w-4 h-4" />}
                  >
                    Save All AI Guidance Rules
                  </Button>
                </CardContent>
              </Card>
            </form>

            {/* Right Column: Dynamic Qualification Builder */}
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <div>
                    <CardTitle className="text-sm flex items-center gap-2">
                      <Target className="w-4 h-4 text-indigo-600" />
                      Dynamic Lead Qualification Builder
                    </CardTitle>
                    <CardDescription>
                      Questions the AI naturally asks high-intent buyers on WhatsApp to collect commercial details.
                    </CardDescription>
                  </div>
                </CardHeader>

                <CardContent className="space-y-4">
                  <form onSubmit={handleCreateField} className="p-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-3">
                    <p className="text-xs font-bold text-slate-800">Add New Qualification Question</p>
                    <Input
                      label="Field Key (e.g. budget, timeline, target_exam)"
                      required
                      placeholder="e.g. preferred_batch_timing"
                      value={newFieldKey}
                      onChange={(e) => setNewFieldKey(e.target.value)}
                    />
                    <Input
                      label="Conversational Prompt"
                      required
                      placeholder="e.g. Which batch timing works best for you (morning or evening)?"
                      value={newFieldPrompt}
                      onChange={(e) => setNewFieldPrompt(e.target.value)}
                    />
                    <Button variant="secondary" size="sm" type="submit" icon={<Plus className="w-3.5 h-3.5" />}>
                      Add Question to Assistant
                    </Button>
                  </form>

                  <div className="space-y-2 divide-y divide-slate-100">
                    {qualificationFields.map((field) => (
                      <div key={field.id} className="pt-3 flex items-start justify-between gap-3">
                        <div>
                          <Badge variant="indigo" size="sm">
                            {field.field_key}
                          </Badge>
                          <p className="text-xs text-slate-800 font-medium mt-1.5 leading-relaxed">{field.question_prompt}</p>
                        </div>
                        <button
                          onClick={() => handleDeleteField(field.id)}
                          className="text-slate-400 hover:text-rose-600 p-1 rounded-lg hover:bg-rose-50"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
