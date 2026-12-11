import React from "react";
import { ChefHat, LogOut, UtensilsCrossed } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Layout({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  const { user, logout } = useAuth();
  const location = useLocation();

  const navItems =
    user?.role === "OWNER"
      ? [
          { label: "Owner Console", to: "/owner" },
          { label: "Kitchen 1 & 2 Live", to: "/kitchen" },
        ]
      : user?.role === "KITCHEN"
        ? [{ label: "Kitchen Dashboard", to: "/kitchen" }]
        : [{ label: "Office Order Portal", to: "/office" }];

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-emerald-900/20 bg-brand-deep text-white shadow-sm">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-mint text-brand-deep">
              <UtensilsCrossed className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight sm:text-lg">
                Annapoorna Tiffin Centre
              </h1>
              <p className="text-xs text-emerald-200">Mysuru Daily Office Lunch Operations</p>
            </div>
          </div>

          <nav className="flex items-center gap-2">
            {navItems.map((item) => {
              const active = location.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
                    active
                      ? "bg-brand-mint text-brand-deep"
                      : "text-emerald-100 hover:bg-emerald-800/70"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-semibold leading-tight">{user?.username}</p>
              <p className="flex items-center justify-end gap-1 text-xs text-emerald-200">
                <ChefHat className="h-3 w-3" />
                {user?.office_name || user?.kitchen_name || "Owner / Admin"}
              </p>
            </div>
            <button
              onClick={logout}
              className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-700 bg-emerald-900/60 px-3 py-1.5 text-xs font-medium text-emerald-100 transition hover:bg-emerald-800"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-slate-900">{title}</h2>
          <p className="mt-1 text-sm text-slate-600">{subtitle}</p>
        </div>
        {children}
      </main>
    </div>
  );
}
