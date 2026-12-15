import { useCallback, useEffect, useState } from "react";
import {
  Building2,
  ChefHat,
  Flame,
  IndianRupee,
  Leaf,
  PackageCheck,
  RefreshCw,
} from "lucide-react";
import { api } from "../../api/client";
import { Layout } from "../../components/Layout";
import { StatCard } from "../../components/StatCard";
import { StatusBadge } from "../../components/StatusBadge";
import { useAuth } from "../../context/AuthContext";
import type { KitchenDashboardResponse, KitchenModel } from "../../types";

function formatIstTime(iso: string): string {
  return new Date(iso).toLocaleTimeString("en-IN", {
    timeZone: "Asia/Kolkata",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function KitchenDashboard() {
  const { user } = useAuth();
  const [kitchens, setKitchens] = useState<KitchenModel[]>([]);
  const [selectedKitchenId, setSelectedKitchenId] = useState<number | undefined>(
    user?.kitchen || undefined
  );
  const [selectedDate, setSelectedDate] = useState<string>("");
  const [dashboard, setDashboard] = useState<KitchenDashboardResponse | null>(null);
  const [autoRefresh, setAutoRefresh] = useState<boolean>(true);
  const [loading, setLoading] = useState<boolean>(true);

  const estimatedOrderValue = dashboard?.kitchen.estimated_order_value;
  const formattedOrderValue =
    estimatedOrderValue === null || estimatedOrderValue === undefined
      ? null
      : new Intl.NumberFormat("en-IN", {
          style: "currency",
          currency: "INR",
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        }).format(Number(estimatedOrderValue));

  useEffect(() => {
    if (user?.role === "OWNER") {
      api.getOwnerKitchens().then((list) => {
        setKitchens(list);
        if (!selectedKitchenId && list.length > 0) {
          setSelectedKitchenId(list[0].id);
        }
      });
    }
  }, [user?.role, selectedKitchenId]);

  const loadDashboard = useCallback(async () => {
    try {
      const data = await api.getKitchenDashboard({
        date: selectedDate || undefined,
        kitchen_id: selectedKitchenId,
      });
      setDashboard(data);
      setSelectedDate((prev) => prev || data.date);
    } finally {
      setLoading(false);
    }
  }, [selectedDate, selectedKitchenId]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(loadDashboard, 15000);
    return () => clearInterval(interval);
  }, [autoRefresh, loadDashboard]);

  return (
    <Layout
      title={dashboard ? `${dashboard.kitchen.code}: ${dashboard.kitchen.name}` : "Kitchen Dashboard"}
      subtitle={
        dashboard
          ? `${dashboard.kitchen.location} • Live preparation quantities for ${dashboard.date}`
          : "Loading kitchen preparation counts..."
      }
    >
      {/* Controls bar */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-emerald-100 bg-white p-4 shadow-sm">
        <div className="flex flex-wrap items-center gap-3">
          {user?.role === "OWNER" && kitchens.length > 0 && (
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Kitchen:
              </span>
              <div className="flex gap-1.5">
                {kitchens.map((k) => (
                  <button
                    key={k.id}
                    onClick={() => setSelectedKitchenId(k.id)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition ${
                      selectedKitchenId === k.id
                        ? "bg-brand-deep text-white"
                        : "bg-brand-mintSoft text-brand-deep hover:bg-brand-mint"
                    }`}
                  >
                    {k.code} – {k.name}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="flex items-center gap-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Date:
            </label>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium focus:border-brand-emerald focus:outline-none"
            />
          </div>
        </div>

        <div className="flex items-center gap-3">
          <label className="inline-flex cursor-pointer items-center gap-2 text-xs font-medium text-slate-600">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
              className="rounded border-slate-300 text-brand-emerald focus:ring-brand-emerald"
            />
            Auto-refresh (15s)
          </label>
          <button
            onClick={loadDashboard}
            className="inline-flex items-center gap-1.5 rounded-xl bg-brand-mintSoft px-3 py-1.5 text-xs font-semibold text-brand-deep transition hover:bg-brand-mint"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh
          </button>
        </div>
      </div>

      {loading || !dashboard ? (
        <div className="rounded-2xl bg-white p-10 text-center text-sm text-slate-500 shadow-sm">
          Loading kitchen preparation dashboard...
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <StatCard
              title="Today's Total Veg"
              value={dashboard.summary.total_veg}
              subtitle="Vegetarian lunch boxes"
              icon={Leaf}
              tone="mint"
            />
            <StatCard
              title="Today's Total Non-Veg"
              value={dashboard.summary.total_non_veg}
              subtitle="Non-veg lunch boxes"
              icon={Flame}
              tone="amber"
            />
            <StatCard
              title="Today's Total Jain"
              value={dashboard.summary.total_jain}
              subtitle="Jain lunch boxes"
              icon={Leaf}
              tone="mint"
            />
            <StatCard
              title="Total Lunch Boxes"
              value={dashboard.summary.total_boxes}
              subtitle={`${dashboard.summary.capacity_utilization_pct}% of ${dashboard.kitchen.daily_capacity} daily capacity`}
              icon={PackageCheck}
              tone="green"
            />
            <StatCard
              title="Confirmed Offices"
              value={dashboard.summary.accepted_orders_count}
              subtitle={`${dashboard.summary.rejected_orders_count} late order(s) excluded`}
              icon={Building2}
              tone="mint"
            />
          </div>

          <section className="mb-6 flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-emerald-200 bg-gradient-to-r from-brand-deep to-brand-green p-6 text-white shadow-sm">
            <div>
              <p className="text-sm font-semibold text-emerald-100">
                Estimated Order Value
              </p>
              <p className="mt-1 text-xs text-emerald-100">
                Accepted orders for {dashboard.date}; calculated with the kitchen's current
                prices from Django Admin. This is not a payment-received total.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <IndianRupee className="h-8 w-8 text-brand-mint" />
              <span className="text-4xl font-bold tracking-tight">
                {formattedOrderValue ?? "Set prices"}
              </span>
            </div>
            {formattedOrderValue === null && (
              <p className="w-full text-xs text-emerald-100">
                Configure both veg and non-veg price per box for this kitchen in Django Admin.
              </p>
            )}
          </section>

          <div className="grid gap-6 lg:grid-cols-3">
            {/* Consolidated Preparation Counts */}
            <section className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm">
              <div className="mb-4 flex items-center gap-2">
                <ChefHat className="h-5 w-5 text-brand-emerald" />
                <h3 className="text-base font-bold text-slate-900">
                  Consolidated Preparation Counts
                </h3>
              </div>

              <div className="space-y-4">
                {dashboard.consolidated_preparation.map((item) => {
                  const pct =
                    dashboard.summary.total_boxes > 0
                      ? Math.round((item.quantity / dashboard.summary.total_boxes) * 100)
                      : 0;
                  return (
                    <div
                      key={item.meal_type}
                      className="rounded-xl border border-slate-100 bg-slate-50 p-4"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-slate-700">{item.label}</span>
                        <span className="text-2xl font-bold text-brand-deep">{item.quantity}</span>
                      </div>
                      <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                        <div
                          className={`h-full rounded-full ${
                            item.meal_type === "VEG"
                              ? "bg-brand-emerald"
                              : item.meal_type === "JAIN"
                                ? "bg-lime-500"
                                : "bg-amber-500"
                          }`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                      <p className="mt-1 text-right text-[11px] font-medium text-slate-500">
                        {pct}% of kitchen total
                      </p>
                    </div>
                  );
                })}
              </div>
            </section>

            {/* Office-Wise Orders */}
            <section className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm lg:col-span-2">
              <h3 className="text-base font-bold text-slate-900">Office-Wise Accepted Orders</h3>
              <p className="mt-0.5 text-xs text-slate-500">
                Only orders accepted before the 10:00 AM IST cutoff are included in preparation.
              </p>

              {dashboard.office_orders.length === 0 ? (
                <p className="py-10 text-center text-sm text-slate-500">
                  No accepted orders for {dashboard.kitchen.code} on {dashboard.date}.
                </p>
              ) : (
                <div className="mt-4 overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-100 text-xs uppercase tracking-wider text-slate-500">
                        <th className="pb-3 pr-3">Office</th>
                        <th className="pb-3 pr-3 text-right">Veg</th>
                        <th className="pb-3 pr-3 text-right">Non-Veg</th>
                        <th className="pb-3 pr-3 text-right">Jain</th>
                        <th className="pb-3 pr-3 text-right">Total</th>
                        <th className="pb-3 pr-3">Time (IST)</th>
                        <th className="pb-3">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {dashboard.office_orders.map((row) => (
                        <tr key={row.order_id} className="hover:bg-slate-50/70">
                          <td className="py-3 pr-3">
                            <p className="font-semibold text-slate-900">{row.office_name}</p>
                            <p className="text-xs text-slate-500">{row.address_area}</p>
                          </td>
                          <td className="py-3 pr-3 text-right font-semibold text-emerald-700">
                            {row.veg_quantity}
                          </td>
                          <td className="py-3 pr-3 text-right font-semibold text-amber-700">
                            {row.non_veg_quantity}
                          </td>
                          <td className="py-3 pr-3 text-right font-semibold text-lime-700">
                            {row.jain_quantity}
                          </td>
                          <td className="py-3 pr-3 text-right font-bold text-slate-900">
                            {row.total_boxes}
                          </td>
                          <td className="py-3 pr-3 text-xs text-slate-500">
                            {formatIstTime(row.submitted_at_ist)} IST
                          </td>
                          <td className="py-3">
                            <StatusBadge status={row.status} />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </div>
        </>
      )}
    </Layout>
  );
}
