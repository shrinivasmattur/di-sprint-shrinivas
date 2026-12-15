export type UserRole = "OWNER" | "KITCHEN" | "OFFICE";

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  office: number | null;
  office_name: string | null;
  office_code: string | null;
  assigned_kitchen_id: number | null;
  assigned_kitchen_name: string | null;
  kitchen: number | null;
  kitchen_name: string | null;
  kitchen_code: string | null;
}

export interface CutoffStatus {
  timezone: string;
  server_time_ist: string;
  today_ist: string;
  cutoff_time: string;
  is_same_day_open: boolean;
  seconds_until_cutoff: number;
}

export type OrderStatus = "ACCEPTED" | "REJECTED";

export interface OrderRecord {
  id: number;
  office: number;
  office_name: string;
  office_code: string;
  kitchen: number;
  kitchen_name: string;
  kitchen_code: string;
  submitted_by_username: string;
  delivery_date: string;
  status: OrderStatus;
  rejection_reason: string;
  veg_quantity: number;
  non_veg_quantity: number;
  jain_quantity: number;
  total_boxes: number;
  submitted_at: string;
  submitted_at_ist: string;
  created_at: string;
}

export interface KitchenDashboardResponse {
  date: string;
  kitchen: {
    id: number;
    name: string;
    code: string;
    location: string;
    daily_capacity: number;
    estimated_order_value: string | null;
  };
  summary: {
    total_veg: number;
    total_non_veg: number;
    total_jain: number;
    total_boxes: number;
    accepted_orders_count: number;
    rejected_orders_count: number;
    capacity_utilization_pct: number;
  };
  consolidated_preparation: Array<{
    meal_type: "VEG" | "NON_VEG" | "JAIN";
    label: string;
    quantity: number;
  }>;
  office_orders: Array<{
    order_id: number;
    office_id: number;
    office_name: string;
    office_code: string;
    address_area: string;
    veg_quantity: number;
    non_veg_quantity: number;
    jain_quantity: number;
    total_boxes: number;
    submitted_at_ist: string;
    status: OrderStatus;
  }>;
}

export interface KitchenModel {
  id: number;
  name: string;
  code: string;
  location: string;
  daily_capacity: number;
  is_active: boolean;
  assigned_office_count: number;
}

export interface OfficeModel {
  id: number;
  name: string;
  code: string;
  address_area: string;
  contact_person: string;
  contact_phone: string;
  assigned_kitchen: number;
  assigned_kitchen_name: string;
  assigned_kitchen_code: string;
  is_active: boolean;
}

export interface KitchenDailyTotal {
  kitchen_id: number;
  kitchen_name: string;
  kitchen_code: string;
  location: string;
  daily_capacity: number;
  assigned_offices_count: number;
  accepted_orders_count: number;
  rejected_orders_count: number;
  total_veg: number;
  total_non_veg: number;
  total_jain: number;
  total_boxes: number;
}

export interface OwnerAnalyticsResponse {
  range_days: number;
  start_date: string;
  end_date: string;
  summary: {
    total_accepted_orders: number;
    total_rejected_orders: number;
    total_veg_boxes: number;
    total_non_veg_boxes: number;
    total_jain_boxes: number;
    total_lunch_boxes: number;
  };
  daily_trends: Array<{
    date: string;
    veg: number;
    non_veg: number;
    jain: number;
    total_boxes: number;
    accepted_orders: number;
    rejected_orders: number;
  }>;
  today_kitchen_totals: KitchenDailyTotal[];
}
