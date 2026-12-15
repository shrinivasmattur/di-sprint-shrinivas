import type {
  CutoffStatus,
  KitchenDashboardResponse,
  KitchenDailyTotal,
  KitchenModel,
  OfficeModel,
  OrderRecord,
  OwnerAnalyticsResponse,
  UserProfile,
} from "../types";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(
  /\/$/,
  ""
);

const ACCESS_KEY = "annapoorna_access_token";
const REFRESH_KEY = "annapoorna_refresh_token";

export class ApiError extends Error {
  status: number;
  data: Record<string, unknown>;

  constructor(message: string, status: number, data: Record<string, unknown> = {}) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

export function getStoredAccessToken(): string | null {
  return localStorage.getItem(ACCESS_KEY);
}

export function setStoredTokens(access: string, refresh: string): void {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearStoredTokens(): void {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredAccessToken();
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const text = await response.text();
  let data: Record<string, unknown> = {};
  if (text) {
    try {
      data = JSON.parse(text) as Record<string, unknown>;
    } catch {
      data = { detail: `Unexpected server response (${response.status}).` };
    }
  }

  if (!response.ok) {
    const detail =
      (typeof data.detail === "string" && data.detail) ||
      (Array.isArray(data.non_field_errors) && String(data.non_field_errors[0])) ||
      Object.values(data).flat().join(" ") ||
      `Request failed (${response.status})`;
    throw new ApiError(detail, response.status, data);
  }

  return data as T;
}

export const api = {
  login: (username: string, password: string) =>
    request<{ access: string; refresh: string; user: UserProfile }>("/api/auth/login/", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  getMe: () => request<UserProfile>("/api/auth/me/"),

  getCutoffStatus: () => request<CutoffStatus>("/api/orders/cutoff-status/"),

  getOfficeOrders: () => request<OrderRecord[]>("/api/office/orders/"),

  submitOfficeOrder: (payload: {
    delivery_date: string;
    veg_quantity: number;
    non_veg_quantity: number;
    jain_quantity: number;
  }) =>
    request<OrderRecord>("/api/office/orders/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getKitchenDashboard: (params: { date?: string; kitchen_id?: number }) => {
    const query = new URLSearchParams();
    if (params.date) query.set("date", params.date);
    if (params.kitchen_id) query.set("kitchen_id", String(params.kitchen_id));
    const qs = query.toString();
    return request<KitchenDashboardResponse>(`/api/kitchen/dashboard/${qs ? `?${qs}` : ""}`);
  },

  getOwnerOrders: (params: {
    date?: string;
    status?: string;
    kitchen_id?: string;
  }) => {
    const query = new URLSearchParams();
    if (params.date) query.set("date", params.date);
    if (params.status) query.set("status", params.status);
    if (params.kitchen_id) query.set("kitchen_id", params.kitchen_id);
    const qs = query.toString();
    return request<OrderRecord[]>(`/api/owner/orders/${qs ? `?${qs}` : ""}`);
  },

  getOwnerKitchenTotals: (date?: string) =>
    request<{ date: string; kitchens: KitchenDailyTotal[] }>(
      `/api/owner/kitchen-totals/${date ? `?date=${date}` : ""}`
    ),

  getOwnerKitchens: () => request<KitchenModel[]>("/api/owner/kitchens/"),

  getOwnerOffices: () => request<OfficeModel[]>("/api/owner/offices/"),

  createOffice: (payload: {
    name: string;
    code: string;
    address_area: string;
    contact_person?: string;
    contact_phone?: string;
    assigned_kitchen: number;
  }) =>
    request<OfficeModel>("/api/owner/offices/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateOffice: (
    officeId: number,
    payload: Partial<{
      assigned_kitchen: number;
      is_active: boolean;
      contact_person: string;
      contact_phone: string;
    }>
  ) =>
    request<OfficeModel>(`/api/owner/offices/${officeId}/`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  getOwnerAnalytics: (days = 14) =>
    request<OwnerAnalyticsResponse>(`/api/owner/analytics/?days=${days}`),
};
