import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { User, TokenResponse, LoginRequest, RegisterRequest, PurchaseDiamondsRequest, PurchaseDiamondsResponse } from '../types'
import api from '../api'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.is_admin ?? false)
  const diamonds = computed(() => user.value?.diamonds ?? 0)
  const lotteryCount = computed(() => user.value?.lottery_count ?? 0)

  const loadStoredUser = () => {
    const storedUser = localStorage.getItem('user')
    if (storedUser && token.value) {
      user.value = JSON.parse(storedUser)
    }
  }

  const login = async (credentials: LoginRequest): Promise<boolean> => {
    isLoading.value = true
    error.value = null
    
    try {
      const response = await api.post<TokenResponse>('/auth/login', credentials)
      token.value = response.data.access_token
      user.value = response.data.user
      
      localStorage.setItem('token', token.value)
      localStorage.setItem('user', JSON.stringify(user.value))
      
      return true
    } catch (err: any) {
      error.value = err.response?.data?.detail || '登录失败'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const register = async (data: RegisterRequest): Promise<boolean> => {
    isLoading.value = true
    error.value = null
    
    try {
      await api.post<User>('/auth/register', data)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.detail || '注册失败'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const purchaseDiamonds = async (amountYuan: number): Promise<boolean> => {
    isLoading.value = true
    error.value = null
    
    try {
      const response = await api.post<PurchaseDiamondsResponse>('/lottery/purchase-diamonds', {
        amount_yuan: amountYuan
      })
      
      if (response.data.success && user.value) {
        user.value.diamonds = response.data.total_diamonds
        localStorage.setItem('user', JSON.stringify(user.value))
      }
      
      return response.data.success
    } catch (err: any) {
      error.value = err.response?.data?.detail || '购买失败'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  const refreshUserInfo = async () => {
    if (!token.value) return
    
    try {
      const response = await api.get<User>('/auth/me')
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(user.value))
    } catch (err) {
      console.error('Failed to refresh user info:', err)
    }
  }

  const updateDiamonds = (newDiamonds: number) => {
    if (user.value) {
      user.value.diamonds = newDiamonds
      localStorage.setItem('user', JSON.stringify(user.value))
    }
  }

  const updateLotteryCount = (newCount: number) => {
    if (user.value) {
      user.value.lottery_count = newCount
      localStorage.setItem('user', JSON.stringify(user.value))
    }
  }

  return {
    user,
    token,
    isLoading,
    error,
    isLoggedIn,
    isAdmin,
    diamonds,
    lotteryCount,
    loadStoredUser,
    login,
    register,
    purchaseDiamonds,
    logout,
    refreshUserInfo,
    updateDiamonds,
    updateLotteryCount
  }
})
