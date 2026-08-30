"use client";

import { useEffect, useState } from "react";
import { ShieldCheck, UserPlus, Trash2, Mail, User, Shield } from "lucide-react";
import Sidebar from "@/components/Sidebar";
import Header from "@/components/Header";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { teamApi, businessApi } from "@/lib/api";
import { formatApiError } from "@/lib/error-formatter";
import { Business } from "@/lib/types";

export default function TeamPage() {
  const [team, setTeam] = useState<any[]>([]);
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const [inviting, setInviting] = useState(false);
  const [error, setError] = useState<any>(null);

  // Invite states
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("admin");

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [teamRes, bizRes] = await Promise.all([
        teamApi.list(),
        businessApi.getMyBusiness()
      ]);
      setTeam(teamRes.data);
      setBusiness(bizRes.data);
    } catch (err: any) {
      console.error("Error loading team", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password.trim() || inviting) return;
    setInviting(true);
    setError(null);

    try {
      await teamApi.invite({
        email,
        full_name: fullName,
        password,
        role
      });
      setEmail("");
      setFullName("");
      setPassword("");
      fetchData();
      alert("Team member successfully invited!");
    } catch (err: any) {
      setError(err);
    } finally {
      setInviting(false);
    }
  };

  const handleRemove = async (userId: string) => {
    if (!confirm("Are you sure you want to revoke this user's workspace access?")) return;
    try {
      await teamApi.remove(userId);
      fetchData();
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
            title="Team Access & RBAC Roles"
            description="Manage multi-user workspace access with strict tenant isolation and role permissions."
            badge={<Badge variant="emerald">{team.length} Active Members</Badge>}
          />

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Invite Form */}
            <Card>
              <CardHeader>
                <div>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <UserPlus className="w-4 h-4 text-emerald-600" />
                    Invite Workspace Member
                  </CardTitle>
                  <CardDescription>Grant dashboard access to staff.</CardDescription>
                </div>
              </CardHeader>

              <CardContent>
                <form onSubmit={handleInvite} className="space-y-3.5">
                  <Input
                    label="Full Name"
                    required
                    placeholder="e.g. Priya Sharma"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />

                  <Input
                    label="Email Address"
                    type="email"
                    required
                    placeholder="priya@business.in"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />

                  <Input
                    label="Temporary Password"
                    type="password"
                    required
                    placeholder="••••••••"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />

                  <div className="space-y-1.5">
                    <label className="block text-xs font-semibold text-slate-700">Role</label>
                    <select
                      value={role}
                      onChange={(e) => setRole(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-xs bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:border-emerald-600 text-slate-900"
                    >
                      <option value="admin">Admin (Manage Inbox, Leads & Knowledge)</option>
                      <option value="owner">Owner (Full Business Control)</option>
                    </select>
                  </div>

                  <Button
                    type="submit"
                    variant="primary"
                    size="md"
                    loading={inviting}
                    className="w-full mt-2"
                  >
                    Add Team Member
                  </Button>
                </form>
              </CardContent>
            </Card>

            {/* Team Members List */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle className="text-sm">Active Members ({team.length})</CardTitle>
              </CardHeader>

              <CardContent className="p-0">
                <div className="divide-y divide-slate-100">
                  {team.map((member) => (
                    <div key={member.user_id} className="p-4 flex items-center justify-between gap-4 hover:bg-slate-50/50">
                      <div className="flex items-center gap-3 min-w-0">
                        <div className="w-9 h-9 rounded-full bg-slate-100 text-slate-800 font-bold text-xs flex items-center justify-center flex-shrink-0 border border-slate-200">
                          {member.full_name ? member.full_name[0].toUpperCase() : "U"}
                        </div>
                        <div className="min-w-0">
                          <p className="text-xs font-bold text-slate-900 truncate">{member.full_name || "Team Member"}</p>
                          <p className="text-[11px] text-slate-500 truncate">{member.email}</p>
                        </div>
                      </div>

                      <div className="flex items-center gap-3 flex-shrink-0">
                        <Badge variant={member.role === "owner" ? "emerald" : "slate"} size="sm">
                          {member.role.toUpperCase()}
                        </Badge>
                        {member.role !== "owner" && (
                          <button
                            onClick={() => handleRemove(member.user_id)}
                            className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg hover:bg-rose-50 transition-colors"
                            title="Revoke access"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    </div>
  );
}
