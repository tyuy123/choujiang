export interface User {
  id: number
  username: string
  phone: string
  points: number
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
  created_at: string
  updated_at: string
}

export interface LotteryRecord {
  id: number
  user_id: number
  prize_id: number | null
  prize_name: string
  points_spent: number
  points_earned: number
  created_at: string
  user?: User
}

export interface LotteryResult {
  success: boolean
  message: string
  prize_name: string | null
  prize_emoji: string | null
  prize_id: number | null
  points_spent: number
  points_earned: number
  remaining_points: number
}

export interface PaginatedResponse<T> {
  total: number
  page: number
  page_size: number
  data: T[]
}

export interface LoginRequest {
  username?: string
  phone?: string
  password: string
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

export interface LotteryStats {
  total_spins: number
  total_users: number
  total_points_spent: number
  total_points_earned: number
  prize_distribution: {
    prize_name: string
    count: number
  }[]
}
