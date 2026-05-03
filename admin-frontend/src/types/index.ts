export interface User {
  id: number
  username: string
  phone: string
  diamonds: number
  is_active: boolean
  is_admin: boolean
  is_super_admin: boolean
  created_at: string
  updated_at: string
}

export interface Prize {
  id: number
  name: string
  emoji: string
  image: string | null
  description: string | null
  probability: number
  quantity: number
  is_active: boolean
  sort_order: number
  value: number
  prize_type: string
  original_quantity: number
  created_at: string
  updated_at: string
}

export interface LotteryRecord {
  id: number
  user_id: number
  lottery_type_id: number | null
  lottery_type_name: string | null
  prize_id: number | null
  prize_name: string
  prize_emoji: string | null
  diamonds_spent: number
  diamonds_earned: number
  is_exchanged: boolean
  created_at: string
  user?: User
  exchange_order?: PrizeExchangeOrder
}

export type PrizeExchangeStatus = 'pending' | 'shipped' | 'received'

export interface PrizeExchangeOrder {
  id: number
  order_no: string
  user_id: number
  lottery_record_id: number
  prize_id: number | null
  prize_name: string
  prize_emoji: string | null
  receiver_name: string
  receiver_phone: string
  province: string
  city: string
  district: string
  address: string
  postal_code: string | null
  status: PrizeExchangeStatus
  logistics_company: string | null
  logistics_no: string | null
  admin_note: string | null
  created_at: string
  updated_at: string
  shipped_at: string | null
  received_at: string | null
  username?: string
}

export interface PrizeExchangeCreate {
  lottery_record_id: number
  receiver_name: string
  receiver_phone: string
  province: string
  city: string
  district: string
  address: string
  postal_code?: string
}

export interface PrizeExchangeUpdate {
  logistics_company?: string
  logistics_no?: string
  admin_note?: string
  status?: PrizeExchangeStatus
}

export interface SystemConfig {
  id: number
  config_key: string
  config_value: string
  config_type: string
  description: string | null
  is_editable: boolean
  created_at: string
  updated_at: string
}

export interface LotteryType {
  id: number
  name: string
  type_code: string
  description: string | null
  cover_image: string | null
  cost_per_spin: number
  is_active: boolean
  sort_order: number
  created_at: string
  updated_at: string
}

export interface LoginRequest {
  username?: string
  phone?: string
  password: string
  captcha_id: string
  captcha_code: string
}

export interface RegisterRequest {
  username: string
  phone: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface PaginatedResponse<T> {
  total: number
  page: number
  page_size: number
  data: T[]
}

export interface LotteryStats {
  total_spins: number
  total_users: number
  total_diamonds_spent: number
  total_diamonds_earned: number
  prize_distribution: {
    prize_name: string
    count: number
  }[]
}

export interface Order {
  id: number
  order_no: string
  user_id: number
  username?: string
  amount_yuan: number
  diamonds: number
  status: 'pending' | 'paid' | 'cancelled' | 'refunded'
  payment_method: string | null
  transaction_id: string | null
  paid_at: string | null
  cancelled_at: string | null
  created_at: string
  updated_at: string
}

export interface UserRechargeStats {
  user_id: number
  username: string
  phone: string
  total_orders: number
  total_amount: number
  total_diamonds: number
  first_order_at: string | null
  last_order_at: string | null
}

export interface RechargeOverview {
  total_orders: number
  total_paid_orders: number
  total_amount: number
  total_diamonds: number
  total_users: number
  avg_amount_per_user: number
  avg_amount_per_order: number
}

export interface DailyStats {
  date: string
  new_users: number
  total_spins: number
  total_diamonds_spent: number
  total_diamonds_earned: number
  total_orders: number
  total_amount: number
}

export interface TrendStats {
  daily: DailyStats[]
}

export interface SendSmsCaptchaRequest {
  phone: string
}

export interface SendSmsCaptchaResponse {
  success: boolean
  message: string
  wait_seconds: number
}

export interface ResetPasswordRequest {
  phone: string
  sms_code: string
  new_password: string
}
