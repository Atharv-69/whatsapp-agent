"use client";

import { useEffect, useState } from "react";
import { Settings, Shield, Key, Phone, Globe, Building, Check, Copy, Sparkles, CheckCircle2 } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input, Textarea } from "@/components/ui/Input";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { businessApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { Business, WhatsAppAccount } from "@/lib/types";

export default function SettingsPage() {
  const [business, setBusiness] = useState<Business | null>(null);
  const [waAccount, setWaAccount] = useState<WhatsAppAccount | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<any>(null);

  // Form states
  const [phoneNumberId, setPhoneNumberId] = useState("");
  const [wabaId, setWabaId] = useState("");
  const [accessToken, setAccessToken] = useState("");
  const [provider, setProvider] = useState("meta_cloud");
  const [businessName, setBusinessName] = useState("");
  const [phone, setPhone] = useState("");
  const [address, setAddress] = useState("");
  const [website, setWebsite] = useState("");

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [bizRes, waRes] = await Promise.all([
        businessApi.getMyBusiness(),
        businessApi.getWhatsAppAccount()
      ]);
      setBusiness(bizRes.data);
      setBusinessName(bizRes.data.name || "");
      setPhone(bizRes.data.phone || "");
      setAddress(bizRes.data.address || "");
      setWebsite(bizRes.data.website || "");

      if (waRes.data) {
        setWaAccount(waRes.data);
        setPhoneNumberId(waRes.data.phone_number_id || "");
        setWabaId(waRes.data.waba_id || "");
        setProvider(waRes.data.provider || "meta_cloud");
      }
    } catch (err: any) {
      console.error("Error loading settings", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleSaveWhatsApp = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await businessApi.updateWhatsAppAccount({
        phone_number_id: phoneNumberId,
        waba_id: wabaId,
        access_token: accessToken || undefined,
        provider
      });
      alert("WhatsApp Cloud API credentials saved successfully!");
      fetchData();
    } catch (err: any) {
      setError(err);
    } finally {
      setSaving(false);
    }
  };

  const handleSaveBusiness = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await businessApi.updateMyBusiness({
        name: businessName,
        phone,
        address,
        website
      });
      alert("Business Profile updated successfully!");
      fetchData();
    } catch (err: any) {
      setError(err);
    } finally {
      setSaving(false);
    }
  };

  const webhookUrl = process.env.NEXT_PUBLIC_API_URL
    ? `${process.env.NEXT_PUBLIC_API_URL.replace(/\/api\/v1\/?$/, "")}/api/v1/webhooks/whatsapp`
    : typeof window !== "undefined"
    ? `${window.location.origin.replace(":3000", ":8000")}/api/v1/webhooks/whatsapp`
    : "https://your-production-domain.com/api/v1/webhooks/whatsapp";

  const handleCopyWebhook = () => {
    navigator.clipboard.writeText(webhookUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const isLiveConnected = provider === "meta_cloud" && Boolean(phoneNumberId && (accessToken || waAccount?.phone_number_id));

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar businessName={business?.name} businessType="SMB Pilot" />
      <div className="flex-1 flex flex-col min-w-0">
        <Header businessName={business?.name} />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

          <PageHeader
            title="WhatsApp & Business Settings"
            description="Configure official Meta WhatsApp Cloud API credentials, webhook endpoints, and business profile."
            badge={
              <Badge variant={isLiveConnected ? "emerald" : provider === "meta_cloud" ? "amber" : "slate"} dot>
                {isLiveConnected
                  ? "Meta WhatsApp Live Connected"
                  : provider === "meta_cloud"
                  ? "Meta Credentials Pending"
                  : "Local Mock Testing Adapter"}
              </Badge>
            }
          />

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* WhatsApp Integration Card */}
            <Card>
              <CardHeader>
                <div>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <Phone className="w-4 h-4 text-emerald-600" />
                    Meta WhatsApp Cloud API v20.0
                  </CardTitle>
                  <CardDescription>
                    Official Graph API integration for high-reliability WhatsApp messaging.
                  </CardDescription>
                </div>
              </CardHeader>

              <CardContent className="space-y-4">
                {/* Webhook Callback Box */}
                <div className="p-4 bg-slate-900 rounded-2xl text-slate-200 text-xs space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-semibold text-slate-400">Meta Webhook Callback URL:</span>
                    <button
                      onClick={handleCopyWebhook}
                      className="text-emerald-400 hover:text-emerald-300 text-[11px] flex items-center gap-1 font-semibold transition-colors"
                    >
                      {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                      {copied ? "Copied" : "Copy URL"}
                    </button>
                  </div>
                  <code className="block p-2.5 bg-slate-800/90 rounded-xl font-mono text-[11px] text-emerald-300 truncate">
                    {webhookUrl}
                  </code>
                  <p className="text-[10px] text-slate-400">
                    Verify Token: <code className="text-white font-mono font-bold">wp_assistant_verify_token</code>
                  </p>
                </div>

                <form onSubmit={handleSaveWhatsApp} className="space-y-3.5">
                  <div className="space-y-1.5">
                    <label className="block text-xs font-semibold text-slate-700">Provider Engine</label>
                    <select
                      value={provider}
                      onChange={(e) => setProvider(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-xs bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-emerald-600 text-slate-900"
                    >
                      <option value="meta_cloud">Meta Cloud WhatsApp API (Production Live)</option>
                      <option value="mock">Local Mock Provider (Testing / Offline)</option>
                    </select>
                  </div>

                  <Input
                    label="Phone Number ID"
                    placeholder="e.g. 109283746592817"
                    value={phoneNumberId}
                    onChange={(e) => setPhoneNumberId(e.target.value)}
                  />

                  <Input
                    label="WhatsApp Business Account ID (WABA ID)"
                    placeholder="e.g. 982374615293847"
                    value={wabaId}
                    onChange={(e) => setWabaId(e.target.value)}
                  />

                  <Input
                    label="Meta System User Access Token"
                    type="password"
                    placeholder="EAAG... (Permanent access token)"
                    value={accessToken}
                    onChange={(e) => setAccessToken(e.target.value)}
                  />

                  <Button
                    type="submit"
                    variant="primary"
                    size="md"
                    loading={saving}
                    className="w-full mt-2"
                  >
                    Save WhatsApp Credentials
                  </Button>
                </form>
              </CardContent>
            </Card>

            {/* Business Profile Card */}
            <Card>
              <CardHeader>
                <div>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <Building className="w-4 h-4 text-slate-700" />
                    Business Profile Information
                  </CardTitle>
                  <CardDescription>
                    Official contact details used for RAG grounding and customer identity.
                  </CardDescription>
                </div>
              </CardHeader>

              <CardContent className="space-y-4">
                <form onSubmit={handleSaveBusiness} className="space-y-3.5">
                  <Input
                    label="Business Display Name"
                    required
                    value={businessName}
                    onChange={(e) => setBusinessName(e.target.value)}
                  />

                  <Input
                    label="Official Phone / WhatsApp"
                    placeholder="+91 98765 43210"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />

                  <Textarea
                    label="Physical Address / Location"
                    rows={2}
                    placeholder="Floor, Building, Street, City, Pincode"
                    value={address}
                    onChange={(e) => setAddress(e.target.value)}
                  />

                  <Input
                    label="Official Website URL"
                    type="url"
                    placeholder="https://yourbusiness.in"
                    value={website}
                    onChange={(e) => setWebsite(e.target.value)}
                  />

                  <Button
                    type="submit"
                    variant="secondary"
                    size="md"
                    loading={saving}
                    className="w-full mt-2"
                  >
                    Update Business Profile
                  </Button>
                </form>
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    </div>
  );
}
