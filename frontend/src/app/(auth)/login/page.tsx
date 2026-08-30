"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Bot, ArrowRight, ShieldCheck, Sparkles, CheckCircle2, MessageSquare, Zap, Target } from "lucide-react";
import { authApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { ErrorAlert } from "@/components/ui/ErrorAlert";

const PRESET_PILOTS = [
  {
    name: "FitZone Gym Mumbai",
    type: "gym",
    email: "pilot_gym@assistant.in",
    password: "password123",
    tagline: "Fitness Club & Gym",
    stats: "₹1,500/mo • Personal Training"
  },
  {
    name: "Spice Route Restaurant",
    type: "restaurant",
    email: "pilot_restaurant@assistant.in",
    password: "password123",
    tagline: "Restaurant & Cafe",
    stats: "Menu • Hours • Reservations"
  },
  {
    name: "Apex IIT & NEET Academy",
    type: "coaching",
    email: "pilot_coaching@assistant.in",
    password: "password123",
    tagline: "Coaching Institute",
    stats: "Batches • Demo Classes • Fees"
  },
  {
    name: "Prime Realty Estates",
    type: "real_estate",
    email: "pilot_realestate@assistant.in",
    password: "password123",
    tagline: "Real Estate Agency",
    stats: "Properties • Site Visits • Budget"
  }
];

export default function LoginPage() {
  const router = useRouter();
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [businessType, setBusinessType] = useState("gym");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      if (isRegister) {
        const res = await authApi.register({
          email,
          password,
          full_name: fullName,
          business_name: businessName,
          business_type_key: businessType
        });
        localStorage.setItem("token", res.data.access_token);
        if (res.data.business) {
          localStorage.setItem("business_id", res.data.business.id);
        }
        router.push("/");
      } else {
        const res = await authApi.login(email, password);
        localStorage.setItem("token", res.data.access_token);
        if (res.data.business) {
          localStorage.setItem("business_id", res.data.business.id);
        }
        router.push("/");
      }
    } catch (err: any) {
      setError(formatApiError(err, "Authentication failed. Please check your email and password."));
    } finally {
      setLoading(false);
    }
  };

  const handleQuickPilot = async (pilot: typeof PRESET_PILOTS[0]) => {
    setError(null);
    setLoading(true);
    try {
      try {
        const loginRes = await authApi.login(pilot.email, pilot.password);
        localStorage.setItem("token", loginRes.data.access_token);
        if (loginRes.data.business) {
          localStorage.setItem("business_id", loginRes.data.business.id);
        }
        router.push("/");
        return;
      } catch (loginErr) {
        const regRes = await authApi.register({
          email: pilot.email,
          password: pilot.password,
          full_name: `Manager (${pilot.name})`,
          business_name: pilot.name,
          business_type_key: pilot.type
        });
        localStorage.setItem("token", regRes.data.access_token);
        if (regRes.data.business) {
          localStorage.setItem("business_id", regRes.data.business.id);
        }
        router.push("/");
      }
    } catch (err: any) {
      setError(formatApiError(err, "Quick pilot setup failed. Please try manual sign in."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center">
      <div className="flex-1 flex flex-col lg:flex-row min-h-screen">
        {/* Left Side: Brand Showcase & Value Proposition */}
        <div className="hidden lg:flex lg:w-1/2 bg-slate-900 text-white p-12 flex-col justify-between relative overflow-hidden">
          {/* Subtle background glow */}
          <div className="absolute -top-24 -left-24 w-96 h-96 bg-emerald-600/20 rounded-full blur-3xl pointer-events-none" />
          <div className="absolute -bottom-24 -right-24 w-96 h-96 bg-teal-600/10 rounded-full blur-3xl pointer-events-none" />

          {/* Top Branding */}
          <div className="relative z-10">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-500 flex items-center justify-center text-white shadow-lg shadow-emerald-500/25">
                <Bot className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-base font-bold text-white tracking-tight">WhatsApp Business Assistant</h1>
                <p className="text-xs text-emerald-400 font-medium">AI Employee for Indian SMBs</p>
              </div>
            </div>

            <div className="mt-12 space-y-4 max-w-lg">
              <Badge variant="emerald" dot>
                Live WhatsApp AI Employee
              </Badge>
              <h2 className="text-3xl font-extrabold text-white tracking-tight leading-tight">
                Turn your WhatsApp into an autonomous sales & customer support engine.
              </h2>
              <p className="text-sm text-slate-300 leading-relaxed">
                Answers customer queries in English, Hindi, and Hinglish. Captures qualified leads, executes appointment bookings, and strictly respects owner discount limits with zero hallucinations.
              </p>
            </div>
          </div>

          {/* Middle: Feature Highlights Preview Card */}
          <div className="relative z-10 bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5 backdrop-blur-sm space-y-3.5 my-8">
            <div className="flex items-center justify-between text-xs pb-3 border-b border-slate-700">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                <span className="font-semibold text-slate-200">Customer Interaction on WhatsApp</span>
              </div>
              <span className="text-[10px] text-slate-400 font-mono">100% Grounded RAG</span>
            </div>

            <div className="space-y-2 text-xs">
              <div className="bg-slate-750 p-2.5 rounded-xl border border-slate-700/60 flex items-start gap-2">
                <MessageSquare className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-medium text-slate-200">Multilingual Fluency</p>
                  <p className="text-[11px] text-slate-400">Natural conversational answers in English, Hindi (हिन्दी), and Hinglish.</p>
                </div>
              </div>

              <div className="bg-slate-750 p-2.5 rounded-xl border border-slate-700/60 flex items-start gap-2">
                <Target className="w-4 h-4 text-indigo-400 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-medium text-slate-200">Commercial Lead Scoring (0-100)</p>
                  <p className="text-[11px] text-slate-400">Auto-detects buyer intent, budget, location, and purchase timeline.</p>
                </div>
              </div>

              <div className="bg-slate-750 p-2.5 rounded-xl border border-slate-700/60 flex items-start gap-2">
                <ShieldCheck className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-medium text-slate-200">Owner Discount & Handoff Guardrails</p>
                  <p className="text-[11px] text-slate-400">Enforces owner discount limits (e.g. 10% max) with seamless 1-click human takeover.</p>
                </div>
              </div>
            </div>
          </div>

          {/* Bottom Footer Trust Info */}
          <div className="relative z-10 flex items-center justify-between text-xs text-slate-400 pt-4 border-t border-slate-800">
            <span>Official Meta Cloud API v20.0</span>
            <span className="flex items-center gap-1.5 text-slate-300 font-medium">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" /> Multi-Tenant Isolated
            </span>
          </div>
        </div>

        {/* Right Side: Authentication Forms & Quick Demos */}
        <div className="flex-1 flex flex-col justify-center py-10 px-6 sm:px-12 lg:px-16 max-w-xl mx-auto w-full">
          {/* Mobile Brand Header */}
          <div className="lg:hidden flex items-center gap-3 mb-8">
            <div className="w-10 h-10 rounded-xl bg-emerald-600 flex items-center justify-center text-white shadow-md">
              <Bot className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">WhatsApp Assistant</h2>
              <p className="text-xs text-slate-500">AI Employee for Indian SMBs</p>
            </div>
          </div>

          <div className="bg-white p-8 rounded-3xl border border-slate-200/90 shadow-sm space-y-6">
            <div>
              <h3 className="text-xl font-bold text-slate-900 tracking-tight">
                {isRegister ? "Create Business Account" : "Sign in to Dashboard"}
              </h3>
              <p className="text-xs text-slate-500 mt-1">
                {isRegister
                  ? "Launch an AI employee configured for your business segment in 60 seconds."
                  : "Welcome back. Access your live WhatsApp inbox, leads, and analytics."}
              </p>
            </div>

            {/* Quick-Start Pilot Demos */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100 space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
                  1-Click Instant Pilot Demo
                </span>
                <span className="text-[10px] uppercase font-bold text-slate-400 bg-white px-2 py-0.5 rounded border border-slate-200">
                  Ready to Test
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2">
                {PRESET_PILOTS.map((pilot) => (
                  <button
                    key={pilot.name}
                    type="button"
                    disabled={loading}
                    onClick={() => handleQuickPilot(pilot)}
                    className="p-2.5 text-left bg-white hover:bg-emerald-50/50 hover:border-emerald-300 border border-slate-200 rounded-xl transition-all group"
                  >
                    <p className="text-xs font-semibold text-slate-800 group-hover:text-emerald-700 truncate">
                      {pilot.name}
                    </p>
                    <p className="text-[10px] text-slate-500 truncate">{pilot.tagline}</p>
                  </button>
                ))}
              </div>
            </div>

            {/* Error Notification Alert */}
            {error && <ErrorAlert error={error} onDismiss={() => setError(null)} />}

            {/* Tab Switcher */}
            <div className="flex rounded-xl bg-slate-100 p-1 text-xs font-semibold text-slate-600">
              <button
                type="button"
                onClick={() => { setIsRegister(false); setError(null); }}
                className={`flex-1 py-2 text-center rounded-lg transition-all ${
                  !isRegister ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => { setIsRegister(true); setError(null); }}
                className={`flex-1 py-2 text-center rounded-lg transition-all ${
                  isRegister ? "bg-white text-slate-900 shadow-xs font-bold" : "hover:text-slate-900"
                }`}
              >
                Create Business
              </button>
            </div>

            {/* Form */}
            <form onSubmit={handleSubmit} className="space-y-4">
              {isRegister && (
                <>
                  <Input
                    label="Business Name"
                    required
                    placeholder="e.g. Royal Fitness Studio"
                    value={businessName}
                    onChange={(e) => setBusinessName(e.target.value)}
                  />

                  <div className="space-y-1.5">
                    <label className="block text-xs font-semibold text-slate-700">Business Segment</label>
                    <select
                      value={businessType}
                      onChange={(e) => setBusinessType(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-sm bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-600/10 text-slate-900"
                    >
                      <option value="gym">Gym & Fitness Club</option>
                      <option value="restaurant">Restaurant / Cafe / Cloud Kitchen</option>
                      <option value="coaching">Coaching & Training Academy</option>
                      <option value="real_estate">Real Estate & Property Agency</option>
                      <option value="custom">Custom Business</option>
                    </select>
                  </div>

                  <Input
                    label="Your Full Name"
                    required
                    placeholder="e.g. Rohan Sharma"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </>
              )}

              <Input
                label="Email Address"
                type="email"
                required
                placeholder="owner@yourbusiness.in"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />

              <Input
                label="Password"
                type="password"
                required
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />

              <Button
                type="submit"
                variant="primary"
                loading={loading}
                className="w-full mt-2"
                icon={<ArrowRight className="w-4 h-4" />}
              >
                {isRegister ? "Launch AI Assistant" : "Sign In to Dashboard"}
              </Button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
