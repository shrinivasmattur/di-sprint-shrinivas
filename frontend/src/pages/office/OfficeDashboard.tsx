import React, { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Calendar,
  CheckCircle2,
  Clock,
  Leaf,
  Package,
  RefreshCw,
  Utensils,
} from "lucide-react";
import { api, ApiError } from "../../api/client";
import { Layout } from "../../components/Layout";
import { StatCard } from "../../components/StatCard";
import { StatusBadge } from "../../components/StatusBadge";
import { useAuth } from "../../context/AuthContext";
import type { CutoffStatus, OrderRecord } from "../../types";

function formatIstDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function formatCountdown(seconds: number): string {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  return `${h}h ${String(m).padStart(2, "0")}m ${String(s).padStart(2, "0")}s`;
}

export function OfficeDashboard() {
  const { user } = useAuth();
  const [cutoff, setCutoff] = useState<CutoffStatus | null>(null);
  const [orders, setOrders] = useState<OrderRecord[]>([]);
  const [deliveryDate, setDeliveryDate] = useState<string>("");
  const [vegQuantity, setVegQuantity] = useState<number>(15);
  const [nonVegQuantity, setNonVegQuantity] = useState<number>(5);
  const [jainQuantity, setJainQuantity] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [feedback, setFeedback] = useState<{ type: "success" | "error"; text: string } | null>(
    null
  );

  const loadData = useCallback(async () => {
    try {
      const [cutoffRes, ordersRes] = await Promise.all([
        api.getCutoffStatus(),
        api.getOfficeOrders(),
      ]);
      setCutoff(cutoffRes);
      setOrders(ordersRes);
      setDeliveryDate((prev) => prev || cutoffRes.today_ist);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
    const timer = setInterval(() => {
      setCutoff((prev) =>
        prev && prev.seconds_until_cutoff > 0
          ? { ...prev, seconds_until_cutoff: prev.seconds_until_cutoff - 1 }
          : prev
      );
    }, 1000);
    return () => clearInterval(timer);
  }, [loadData]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    setSubmitting(true);
    try {
      const created = await api.submitOfficeOrder({
        delivery_date: deliveryDate,
        veg_quantity: Number(vegQuantity),
        non_veg_quantity: Number(nonVegQuantity),
        jain_quantity: Number(jainQuantity),
      });
      setFeedback({
        type: "success",
        text: `Order #${created.id} accepted for ${created.delivery_date} (${created.veg_quantity} Veg, ${created.non_veg_quantity} Non-Veg, ${created.jain_quantity} Jain) routed to ${created.kitchen_name}.`,
      });
      await loadData();
    } catch (err) {
      setFeedback({
        type: "error",
        text: err instanceof ApiError ? err.message : "Failed to submit order.",
      });
      await loadData();
    } finally {
      setSubmitting(false);
    }
  };

  const isSameDaySelected = cutoff ? deliveryDate === cutoff.today_ist : false;
  const sameDayClosed = Boolean(cutoff && isSameDaySelected && !cutoff.is_same_day_open);
  const acceptedOrders = orders.filter((o) => o.status === "ACCEPTED");
  const totalBoxesOrdered = acceptedOrders.reduce((acc, o) => acc + o.total_boxes, 0);

  return (
    <Layout
      title={user?.office_name || "Office Ordering Portal"}
      subtitle={`Assigned preparation hub: ${user?.assigned_kitchen_name || "Pending assignment"}`}
    >
      {/* Server-authoritative 10:00 AM IST Cutoff Banner */}
      {cutoff && (
        <div
          className={`mb-6 flex flex-wrap items-center justify-between gap-4 rounded-2xl border p-4 ${
            cutoff.is_same_day_open
              ? "border-emerald-200 bg-brand-mintSoft text-brand-deep"
              : "border-amber-200 bg-amber-50 text-amber-900"
          }`}
        >
          <div className="flex items-center gap-3">
            <Clock className="h-5 w-5 shrink-0" />
            <div>
              <p className="text-sm font-bold">
                {cutoff.is_same_day_open
                  ? `Same-day ordering OPEN — ${formatCountdown(cutoff.seconds_until_cutoff)} left until 10:00 AM IST`
                  : "Same-day 10:00 AM IST cutoff has passed — future delivery dates remain open"}
              </p>
              <p className="text-xs opacity-80">
                Server IST clock: {formatIstDateTime(cutoff.server_time_ist)} (Cutoff enforced on
                server)
              </p>
            </div>
          </div>
          <button
            onClick={loadData}
            className="inline-flex items-center gap-1.5 rounded-lg bg-white px-3 py-1.5 text-xs font-semibold shadow-sm transition hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Sync Server Clock
          </button>
        </div>
      )}

      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <StatCard
          title="Accepted Orders"
          value={acceptedOrders.length}
          subtitle="Confirmed by Annapoorna"
          icon={CheckCircle2}
          tone="mint"
        />
        <StatCard
          title="Total Boxes Ordered"
          value={totalBoxesOrdered}
          subtitle="Across accepted deliveries"
          icon={Package}
          tone="green"
        />
        <StatCard
          title="Assigned Kitchen"
          value={user?.assigned_kitchen_name || "—"}
          subtitle="Configurable by Owner"
          icon={Utensils}
          tone="mint"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Order Submission Form */}
        <section className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm lg:col-span-2">
          <h3 className="text-base font-bold text-slate-900">Place Lunch Box Order</h3>
          <p className="mt-1 text-xs text-slate-500">
            Select delivery date and meal box quantities. Same-day orders must be placed before
            10:00 AM IST.
          </p>

          {feedback && (
            <div
              className={`mt-4 flex items-start gap-2 rounded-xl border p-3 text-xs ${
                feedback.type === "success"
                  ? "border-emerald-200 bg-brand-mintSoft text-brand-deep"
                  : "border-rose-200 bg-rose-50 text-rose-800"
              }`}
            >
              {feedback.type === "success" ? (
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-brand-emerald" />
              ) : (
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
              )}
              <span>{feedback.text}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
                Delivery Date
              </label>
              <div className="relative mt-1.5">
                <Calendar className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="date"
                  required
                  value={deliveryDate}
                  min={cutoff?.today_ist}
                  onChange={(e) => setDeliveryDate(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>
              {sameDayClosed && (
                <p className="mt-1.5 text-xs font-medium text-rose-700">
                  Note: Today&apos;s 10:00 AM cutoff has passed. Submitting for today will be
                  rejected by the server; pick tomorrow or a future date for an accepted order.
                </p>
              )}
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div>
                <label className="flex items-center gap-1 text-xs font-semibold uppercase tracking-wider text-slate-600">
                  <Leaf className="h-3.5 w-3.5 text-brand-emerald" />
                  Veg Boxes
                </label>
                <input
                  type="number"
                  min={0}
                  max={5000}
                  required
                  value={vegQuantity}
                  onChange={(e) => setVegQuantity(Math.max(0, Number(e.target.value)))}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm font-semibold focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
                  Non-Veg Boxes
                </label>
                <input
                  type="number"
                  min={0}
                  max={5000}
                  required
                  value={nonVegQuantity}
                  onChange={(e) => setNonVegQuantity(Math.max(0, Number(e.target.value)))}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm font-semibold focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
                  Jain Boxes
                </label>
                <input
                  type="number"
                  min={0}
                  max={5000}
                  required
                  value={jainQuantity}
                  onChange={(e) => setJainQuantity(Math.max(0, Number(e.target.value)))}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm font-semibold focus:border-brand-emerald focus:outline-none focus:ring-2 focus:ring-brand-mint"
                />
              </div>
            </div>

            <div className="flex items-center justify-between rounded-xl bg-slate-50 px-4 py-3 text-sm">
              <span className="font-medium text-slate-600">Total Lunch Boxes</span>
              <span className="text-lg font-bold text-brand-deep">
                {Number(vegQuantity) + Number(nonVegQuantity) + Number(jainQuantity)}
              </span>
            </div>

            <button
              type="submit"
              disabled={submitting || loading}
              className="w-full rounded-xl bg-brand-deep py-2.5 text-sm font-semibold text-white transition hover:bg-brand-green disabled:opacity-60"
            >
              {submitting ? "Submitting..." : "Submit Lunch Order"}
            </button>
          </form>
        </section>

        {/* Previous Orders Table */}
        <section className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm lg:col-span-3">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900">Previous Orders</h3>
              <p className="text-xs text-slate-500">
                Complete history of accepted and late-rejected submissions
              </p>
            </div>
          </div>

          {loading ? (
            <p className="py-8 text-center text-sm text-slate-500">Loading order history...</p>
          ) : orders.length === 0 ? (
            <p className="py-8 text-center text-sm text-slate-500">
              No orders submitted yet for this office.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-xs uppercase tracking-wider text-slate-500">
                    <th className="pb-3 pr-3">Delivery</th>
                    <th className="pb-3 pr-3">Kitchen</th>
                    <th className="pb-3 pr-3 text-right">Veg</th>
                    <th className="pb-3 pr-3 text-right">Non-Veg</th>
                    <th className="pb-3 pr-3 text-right">Jain</th>
                    <th className="pb-3 pr-3 text-right">Total</th>
                    <th className="pb-3 pr-3">Submitted (IST)</th>
                    <th className="pb-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {orders.map((order) => (
                    <tr key={order.id} className="hover:bg-slate-50/70">
                      <td className="py-3 pr-3 font-medium text-slate-900">
                        {order.delivery_date}
                      </td>
                      <td className="py-3 pr-3 text-xs text-slate-600">{order.kitchen_code}</td>
                      <td className="py-3 pr-3 text-right font-semibold text-emerald-700">
                        {order.veg_quantity}
                      </td>
                      <td className="py-3 pr-3 text-right font-semibold text-amber-700">
                        {order.non_veg_quantity}
                      </td>
                      <td className="py-3 pr-3 text-right font-semibold text-lime-700">
                        {order.jain_quantity}
                      </td>
                      <td className="py-3 pr-3 text-right font-bold text-slate-900">
                        {order.total_boxes}
                      </td>
                      <td className="py-3 pr-3 text-xs text-slate-500">
                        {formatIstDateTime(order.submitted_at_ist)}
                      </td>
                      <td className="py-3">
                        <StatusBadge status={order.status} />
                        {order.rejection_reason && (
                          <p className="mt-1 max-w-xs text-[11px] text-rose-700">
                            {order.rejection_reason}
                          </p>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </Layout>
  );
}
