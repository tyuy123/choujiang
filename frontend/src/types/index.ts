export interface User {
  id: number
  username: string
  phone: string
  diamonds: number
  lottery_count: number
  is_active: boolean
  is_admin: boolean
  avatar: string | null
  nickname: string | null
  age: number | null
  gender: string | null
  province: string | null
  city: string | null
  district: string | null
  address: string | null
  bio: string | null
  invite_code: string | null
  inviter_id: number | null
  inviter_modified: boolean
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
  is_exchanged: boolean
  created_at: string
  user?: User
  exchange_order?: PrizeExchangeOrder
}

export interface LotteryResult {
  success: boolean
  message: string
  prize_name: string | null
  prize_emoji: string | null
  prize_id: number | null
  diamonds_spent: number
  diamonds_earned: number
  remaining_diamonds: number
  remaining_lottery_count: number
  used_lottery_count: boolean
  is_jackpot: boolean
}

export interface BatchLotteryPrize {
  index: number
  prize_name: string
  prize_emoji: string
  prize_id: number
  diamonds_earned: number
  is_jackpot: boolean
}

export interface BatchLotteryResult {
  success: boolean
  message: string
  count: number
  total_diamonds_spent: number
  total_diamonds_earned: number
  remaining_diamonds: number
  remaining_lottery_count: number
  used_lottery_count: number
  prizes: BatchLotteryPrize[]
  jackpot_prizes: BatchLotteryPrize[]
}

export interface PurchaseDiamondsRequest {
  amount_yuan: number
}

export interface PurchaseDiamondsResponse {
  success: boolean
  message: string
  amount_yuan: number
  diamonds_earned: number
  total_diamonds: number
}

export interface PaginatedResponse<T> {
  total: number
  page: number
  page_size: number
  data: T[]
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
  captcha_id: string
  captcha_code: string
  invite_code?: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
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

export interface JackpotNotice {
  id: number
  user_id: number
  username: string
  prize_id: number
  prize_name: string
  prize_emoji: string | null
  lottery_type_name: string | null
  is_broadcast: boolean
  created_at: string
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

export interface CheckinStatusResponse {
  success: boolean
  data: {
    has_checked_in_today: boolean
    checkin_date: string
    diamonds_reward: number
    lottery_count_reward: number
    current_lottery_count: number
  }
}

export interface CheckinResponse {
  success: boolean
  message: string
  data: {
    checkin_id: number
    checkin_date: string
    diamonds_reward: number
    lottery_count_reward: number
    new_diamonds_balance: number
    new_lottery_count: number
  }
}

export interface RankingUser {
  user_id: number
  username: string
  nickname: string | null
  avatar: string | null
  total_count?: number
  total_value?: number
}

export interface LotteryCountRankingResponse {
  success: boolean
  data: {
    ranking_type: string
    lottery_type_id: number | null
    days: number | null
    list: RankingUser[]
  }
}

export interface PrizeValueRankingResponse {
  success: boolean
  data: {
    ranking_type: string
    lottery_type_id: number | null
    days: number | null
    list: RankingUser[]
  }
}

export interface RankingSummaryResponse {
  success: boolean
  data: {
    days: number
    count_ranking: RankingUser[]
    value_ranking: RankingUser[]
    lottery_types: {
      id: number
      name: string
    }[]
  }
}

export type PrizeExchangeStatus = 'pending' | 'shipped' | 'received'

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

export interface PrizeExchangeUpdate {
  logistics_company?: string
  logistics_no?: string
  admin_note?: string
  status?: PrizeExchangeStatus
}
