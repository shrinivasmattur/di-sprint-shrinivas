import React, { useCallback, useEffect, useState } from "react";
import {
  BarChart3,
  Building2,
  CheckCircle2,
  ChefHat,
  Leaf,
  Plus,
  XCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, ApiError } from "../../api/client";
import { Layout } from "../../components/Layout";
import { StatCard } from "../../components/StatCard";
import { StatusBadge } from "../../components/StatusBadge";
import type {
  KitchenDailyTotal,
  KitchenModel,
  OfficeModel,
  OrderRecord,
  OwnerAnalyticsResponse,
} from "../../types";

type OwnerTab = "overview" | "orders" | "offices";

function formatIstDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export function OwnerDashboard() {
  const [activeTab, setActiveTab] = useState<OwnerTab>("overview");
  const [analytics, setAnalytics] = useState<OwnerAnalyticsResponse | null>(null);
  const [kitchenTotals, setKitchenTotals] = useState<KitchenDailyTotal[]>([]);
  const [kitchens, setKitchens] = useState<KitchenModel[]>([]);
  const [offices, setOffices] = useState<OfficeModel[]>([]);
  const [orders, setOrders] = useState<OrderRecord[]>([]);
  const [filterDate, setFilterDate] = useState<string>("");
  const [filterStatus, setFilterStatus] = useState<string>("");
  const [filterKitchen, setFilterKitchen] = useState<string>("");
  const [daysRange, setDaysRange] = useState<number>(14);
  const [loading, setLoading] = useState<boolean>(true);
  const [notice, setNotice] = useState<string | null>(null);

  // Add Office modal/form state
  const [newOffice, setNewOffice] = useState({
    name: "",
    code: "",
    address_area: "",
    contact_person: "",
    contact_phone: "",
    assigned_kitchen: 0,
  });

  const loadAll = useCallback(async () => {
    try {
      const [analyticsRes, totalsRes, kitchensRes, officesRes, ordersRes] = await Promise.all([
        api.getOwnerAnalytics(daysRange),
        api.getOwnerKitchenTotals(),
        api.getOwnerKitchens(),
        api.getOwnerOffices(),
        api.getOwnerOrders({
          date: filterDate || undefined,
          status: filterStatus || undefined,
          kitchen_id: filterKitchen || undefined,
        }),
      ]);
      setAnalytics(analyticsRes);
      setKitchenTotals(totalsRes.kitchens);
      setKitchens(kitchensRes);
      setOffices(officesRes);
      setOrders(ordersRes);
      if (kitchensRes.length > 0) {
        setNewOffice((prev) =>
          prev.assigned_kitchen ? prev : { ...prev, assigned_kitchen: kitchensRes[0].id }
        );
      }
    } finally {
      setLoading(false);
    }
  }, [daysRange, filterDate, filterStatus, filterKitchen]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleKitchenReassign = async (officeId: number, kitchenId: number) => {
    setNotice(null);
    await api.updateOffice(officeId, { assigned_kitchen: kitchenId });
    setNotice("Updated office kitchen assignment. New orders will route automatically.");
    await loadAll();
  };

  const handleToggleOfficeActive = async (office: OfficeModel) => {
    setNotice(null);
    await api.updateOffice(office.id, { is_active: !office.is_active });
    await loadAll();
  };

  const handleCreateOffice = async (e: React.FormEvent) => {
    e.preventDefault();
    setNotice(null);
    try {
      await api.createOffice(newOffice);
      setNewOffice({
        name: "",
        code: "",
        address_area: "",
        contact_person: "",
        contact_phone: "",
        assigned_kitchen: kitchens[0]?.id || 0,
      });
      setNotice("New corporate office created and assigned.");
      await loadAll();
    } catch (err) {
      setNotice(err instanceof ApiError ? err.message : "Could not create office.");
    }
  };

  return (
    <Layout
      title="Owner Operations & Analytics Console"
      subtitle="Monitor both Mysuru kitchens, audit 10:00 AM cutoff rejections, and configure office assignments"
    >
      {/* Navigation Tabs */}
      <div className="mb-6 flex flex-wrap gap-2">
        {[
          { id: "overview" as const, label: "Daily Totals & Analytics" },
          { id: "orders" as const, label: "All Orders & Cutoff Audit" },
          { id: "offices" as const, label: "Manage Offices & Kitchens" },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`rounded-xl px-4 py-2 text-sm font-semibold transition ${
              activeTab === tab.id
                ? "bg-brand-deep text-white shadow-sm"
                : "border border-emerald-100 bg-white text-slate-700 hover:bg-brand-mintSoft"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {notice && (
        <div className="mb-4 rounded-xl border border-emerald-200 bg-brand-mintSoft px-4 py-3 text-xs font-medium text-brand-deep">
          {notice}
        </div>
      )}

      {loading || !analytics ? (
        <div className="rounded-2xl bg-white p-10 text-center text-sm text-slate-500 shadow-sm">
          Loading owner console...
        </div>
      ) : (
        <>
          {activeTab === "overview" && (
            <div className="space-y-6">
              {/* Summary KPIs */}
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                <StatCard
                  title={`Lunch Boxes (${daysRange}d)`}
                  value={analytics.summary.total_lunch_boxes}
                  subtitle={`${analytics.summary.total_accepted_orders} accepted orders`}
                  icon={BarChart3}
                  tone="green"
                />
                <StatCard
                  title={`Veg Boxes (${daysRange}d)`}
                  value={analytics.summary.total_veg_boxes}
                  subtitle="Accepted vegetarian count"
                  icon={Leaf}
                  tone="mint"
                />
                <StatCard
                  title={`Non-Veg Boxes (${daysRange}d)`}
                  value={analytics.summary.total_non_veg_boxes}
                  subtitle="Accepted non-veg count"
                  icon={CheckCircle2}
                  tone="amber"
                />
                <StatCard
                  title={`Jain Boxes (${daysRange}d)`}
                  value={analytics.summary.total_jain_boxes}
                  subtitle="Accepted Jain count"
                  icon={Leaf}
                  tone="mint"
                />
                <StatCard
                  title={`Rejected Late (${daysRange}d)`}
                  value={analytics.summary.total_rejected_orders}
                  subtitle="Submitted >= 10:00 AM IST"
                  icon={XCircle}
                  tone="rose"
                />
              </div>

              {/* Today's Kitchen-Wise Totals */}
              <div className="grid gap-4 md:grid-cols-2">
                {kitchenTotals.map((kt) => (
                  <div
                    key={kt.kitchen_id}
                    className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <span className="inline-flex items-center gap-1 rounded-full bg-brand-mint px-2.5 py-0.5 text-xs font-bold text-brand-deep">
                          <ChefHat className="h-3.5 w-3.5" />
                          {kt.kitchen_code}
                        </span>
                        <h3 className="mt-2 text-lg font-bold text-slate-900">{kt.kitchen_name}</h3>
                        <p className="text-xs text-slate-500">
                          {kt.location} • {kt.assigned_offices_count} assigned office(s)
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="text-xs font-semibold uppercase text-slate-500">Today Total</p>
                        <p className="text-3xl font-bold text-brand-deep">{kt.total_boxes}</p>
                        <p className="text-xs text-slate-500">Capacity: {kt.daily_capacity}</p>
                      </div>
                    </div>

                    <div className="mt-4 grid grid-cols-4 gap-3 rounded-xl bg-slate-50 p-3 text-center">
                      <div>
                        <p className="text-[11px] font-semibold uppercase text-slate-500">Veg</p>
                        <p className="text-lg font-bold text-emerald-700">{kt.total_veg}</p>
                      </div>
                      <div>
                        <p className="text-[11px] font-semibold uppercase text-slate-500">
                          Non-Veg
                        </p>
                        <p className="text-lg font-bold text-amber-700">{kt.total_non_veg}</p>
                      </div>
                      <div>
                        <p className="text-[11px] font-semibold uppercase text-slate-500">Jain</p>
                        <p className="text-lg font-bold text-lime-700">{kt.total_jain}</p>
                      </div>
                      <div>
                        <p className="text-[11px] font-semibold uppercase text-slate-500">
                          Rejected
                        </p>
                        <p className="text-lg font-bold text-rose-700">
                          {kt.rejected_orders_count}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Recharts Historical Trends */}
              <div className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm">
                <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      Daily Lunch Box Volume by Meal Type
                    </h3>
                    <p className="text-xs text-slate-500">
                      Historical accepted orders across both kitchens
                    </p>
                  </div>
                  <select
                    value={daysRange}
                    onChange={(e) => setDaysRange(Number(e.target.value))}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700"
                  >
                    <option value={7}>Last 7 days</option>
                    <option value={14}>Last 14 days</option>
                    <option value={30}>Last 30 days</option>
                  </select>
                </div>

                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.daily_trends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="veg" name="Veg Boxes" stackId="a" fill="#059669" />
                      <Bar dataKey="jain" name="Jain Boxes" stackId="a" fill="#84CC16" />
                      <Bar dataKey="non_veg" name="Non-Veg Boxes" stackId="a" fill="#F59E0B" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}

          {activeTab === "orders" && (
            <div className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-base font-bold text-slate-900">
                    All Office Orders (Accepted & Rejected)
                  </h3>
                  <p className="text-xs text-slate-500">
                    Filter historical reports by delivery date, kitchen, or cutoff status
                  </p>
                </div>

                <div className="flex flex-wrap gap-2">
                  <input
                    type="date"
                    value={filterDate}
                    onChange={(e) => setFilterDate(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs"
                  />
                  <select
                    value={filterStatus}
                    onChange={(e) => setFilterStatus(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs"
                  >
                    <option value="">All Statuses</option>
                    <option value="ACCEPTED">Accepted</option>
                    <option value="REJECTED">Rejected (Late)</option>
                  </select>
                  <select
                    value={filterKitchen}
                    onChange={(e) => setFilterKitchen(e.target.value)}
                    className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs"
                  >
                    <option value="">All Kitchens</option>
                    {kitchens.map((k) => (
                      <option key={k.id} value={String(k.id)}>
                        {k.code} – {k.name}
                      </option>
                    ))}
                  </select>
                  {(filterDate || filterStatus || filterKitchen) && (
                    <button
                      onClick={() => {
                        setFilterDate("");
                        setFilterStatus("");
                        setFilterKitchen("");
                      }}
                      className="rounded-xl bg-slate-100 px-3 py-1.5 text-xs font-semibold text-slate-600"
                    >
                      Clear
                    </button>
                  )}
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 text-xs uppercase tracking-wider text-slate-500">
                      <th className="pb-3 pr-3">Delivery</th>
                      <th className="pb-3 pr-3">Office</th>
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
                        <td className="py-3 pr-3 font-medium">{order.delivery_date}</td>
                        <td className="py-3 pr-3 font-semibold text-slate-900">
                          {order.office_name}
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
                        <td className="py-3 pr-3 text-right font-bold">{order.total_boxes}</td>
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
            </div>
          )}

          {activeTab === "offices" && (
            <div className="grid gap-6 lg:grid-cols-3">
              {/* Offices Table */}
              <div className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm lg:col-span-2">
                <div className="mb-4 flex items-center gap-2">
                  <Building2 className="h-5 w-5 text-brand-emerald" />
                  <h3 className="text-base font-bold text-slate-900">
                    Corporate Offices & Kitchen Assignments
                  </h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-100 text-xs uppercase tracking-wider text-slate-500">
                        <th className="pb-3 pr-3">Office</th>
                        <th className="pb-3 pr-3">Area</th>
                        <th className="pb-3 pr-3">Assigned Kitchen</th>
                        <th className="pb-3">Active</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {offices.map((office) => (
                        <tr key={office.id}>
                          <td className="py-3 pr-3">
                            <p className="font-semibold text-slate-900">{office.name}</p>
                            <p className="text-xs text-slate-500">{office.code}</p>
                          </td>
                          <td className="py-3 pr-3 text-xs text-slate-600">{office.address_area}</td>
                          <td className="py-3 pr-3">
                            <select
                              value={office.assigned_kitchen}
                              onChange={(e) =>
                                handleKitchenReassign(office.id, Number(e.target.value))
                              }
                              className="rounded-lg border border-emerald-200 bg-brand-mintSoft px-2.5 py-1.5 text-xs font-semibold text-brand-deep"
                            >
                              {kitchens.map((k) => (
                                <option key={k.id} value={k.id}>
                                  {k.code} – {k.name}
                                </option>
                              ))}
                            </select>
                          </td>
                          <td className="py-3">
                            <button
                              onClick={() => handleToggleOfficeActive(office)}
                              className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
                                office.is_active
                                  ? "bg-brand-mint text-brand-deep"
                                  : "bg-slate-200 text-slate-600"
                              }`}
                            >
                              {office.is_active ? "Active" : "Paused"}
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Add New Office */}
              <div className="rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm">
                <div className="mb-4 flex items-center gap-2">
                  <Plus className="h-5 w-5 text-brand-emerald" />
                  <h3 className="text-base font-bold text-slate-900">Add New Office</h3>
                </div>
                <form onSubmit={handleCreateOffice} className="space-y-3">
                  <input
                    type="text"
                    required
                    placeholder="Office Name (e.g. Infosys Mysuru Gate 2)"
                    value={newOffice.name}
                    onChange={(e) => setNewOffice({ ...newOffice, name: e.target.value })}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                  <input
                    type="text"
                    required
                    placeholder="Short Code (e.g. INF2)"
                    value={newOffice.code}
                    onChange={(e) =>
                      setNewOffice({ ...newOffice, code: e.target.value.toUpperCase() })
                    }
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                  <input
                    type="text"
                    required
                    placeholder="Area / Address in Mysuru"
                    value={newOffice.address_area}
                    onChange={(e) => setNewOffice({ ...newOffice, address_area: e.target.value })}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                  <input
                    type="text"
                    placeholder="Contact Person"
                    value={newOffice.contact_person}
                    onChange={(e) => setNewOffice({ ...newOffice, contact_person: e.target.value })}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  />
                  <select
                    value={newOffice.assigned_kitchen}
                    onChange={(e) =>
                      setNewOffice({ ...newOffice, assigned_kitchen: Number(e.target.value) })
                    }
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                  >
                    {kitchens.map((k) => (
                      <option key={k.id} value={k.id}>
                        Assign to {k.code} – {k.name}
                      </option>
                    ))}
                  </select>
                  <button
                    type="submit"
                    className="w-full rounded-xl bg-brand-deep py-2.5 text-sm font-semibold text-white transition hover:bg-brand-green"
                  >
                    Create & Assign Office
                  </button>
                </form>
              </div>
            </div>
          )}
        </>
      )}
    </Layout>
  );
}
