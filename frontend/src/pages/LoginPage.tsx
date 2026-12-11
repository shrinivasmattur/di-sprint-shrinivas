import React, { useState } from "react";
import { AlertCircle, ChefHat, Lock, User, UtensilsCrossed } from "lucide-react";
import { Navigate, useNavigate } from "react-router-dom";
import { ApiError } from "../api/client";
import { defaultRouteForRole } from "../components/ProtectedRoute";
import { useAuth } from "../context/AuthContext";

const DEMO_ACCOUNTS = [
  { role: "Owner / Admin", username: "owner" },
  { role: "Kitchen 1 (Central)", username: "kitchen1" },
  { role: "Kitchen 2 (Hebbal)", username: "kitchen2" },
  { role: "Hebbal Software Office", username: "hebbal_office" },
  { role: "Saraswathipuram Bank", username: "saraswathipuram_office" },
  { role: "Law College Office", username: "law_college_office" },
  { role: "Hospital Admin", username: "hospital_office" },
];

export function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (user) {
    return <Navigate to={defaultRouteForRole(user.role)} replace />;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const profile = await login(username.trim(), password);
      navigate(defaultRouteForRole(profile.role), { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in. Check credentials.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col justify-center bg-gradient-to-br from-brand-deep via-brand-green to-emerald-900 px-4 py-10">
      <div className="mx-auto w-full max-w-md">
        <div className="mb-6 text-center text-white">
          <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-mint text-brand-deep shadow-lg">
            <UtensilsCrossed className="h-7 w-7" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight">Annapoorna Tiffin Centre</h1>
          <p className="mt-1 text-sm text-emerald-200">
            Mysuru Lunch Orders & Dual-Kitchen Operations Portal
          </p>
        </div>

        <div className="rounded-2xl bg-white p-6 shadow-xl sm:p-8">
          <h2 className="text-lg font-bold text-slate-900">Sign in to your portal</h2>
          <p className="mt-1 text-xs text-slate-500">
            Same-day lunch orders close strictly at 10:00 AM IST.
          </p>

          {error && (
            <div className="mt-4 flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
                Username
              </label>
              <div className="relative mt-1.5">
                <User className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="text"
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="e.g. hebbal_office"
                  className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
                Password
              </label>
              <div className="relative mt-1.5">
                <Lock className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-xl bg-brand-deep py-2.5 text-sm font-semibold text-white transition hover:bg-brand-green disabled:opacity-60"
            >
              {submitting ? "Signing in..." : "Sign In"}
            </button>
          </form>

          <div className="mt-6 border-t border-slate-100 pt-4">
            <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold text-slate-600">
              <ChefHat className="h-3.5 w-3.5 text-brand-emerald" />
              Quick-fill seeded usernames (enter your configured seed password):
            </p>
            <div className="flex flex-wrap gap-1.5">
              {DEMO_ACCOUNTS.map((acct) => (
                <button
                  key={acct.username}
                  type="button"
                  onClick={() => setUsername(acct.username)}
                  className="rounded-lg border border-emerald-200 bg-brand-mintSoft px-2 py-1 text-[11px] font-medium text-brand-deep transition hover:bg-brand-mint"
                  title={acct.role}
                >
                  {acct.username}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
