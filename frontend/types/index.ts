// types.ts

export interface Service {
  id: number;
  slug: string;
  name: string;
  description: string;
  detailed_description?: string;
  category: string;
  icon: string;
  image_path?: string;
  is_active: boolean;
  parent_service_id?: number;
  service_type: string;
  sort_order: number;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  status: string;
  email_verified: boolean;
  phone_number: string | null;
  cnic_id: string | null;
  service_area: string | null;
  vehicle_details: string | null;
  created_at: string;
  updated_at: string;
  last_login: string | null;
}

export interface Booking {
  id: number;
  customer_id: number;
  washer_id: number | null;
  service_type: string;
  vehicle_type: string;
  status: string;
  booking_date: string;
  assigned_at: string | null;
  accepted_at: string | null;
  completed_at: string | null;
  total_amount: number;
  created_at: string;
  updated_at: string;
}

export interface Media {
  id: number;
  filename: string;
  original_filename: string;
  file_path: string;
  file_size: number;
  content_type: string;
  file_category: string;
  uploaded_by: number;
  created_at: string;
  updated_at: string;
}

export interface Membership {
  id: number;
  user_id: number;
  plan_id: number;
  start_date: string;
  end_date: string;
  status: string;
  created_at: string;
  updated_at: string;
}