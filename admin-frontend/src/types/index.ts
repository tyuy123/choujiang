export interface User {
  id: number
  username: string
  phone: string
  diamonds: number
  is_active: boolean
  is_admin: boolean
  created_at: string
  updated_at: string
}

export interface Prize {
  id: number
  name: string
  emoji: string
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
  created_at: string
  user?: User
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
