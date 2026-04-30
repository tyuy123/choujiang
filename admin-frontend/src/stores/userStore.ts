import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { User, TokenResponse, LoginRequest } from '../types'
import api from '../api'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.is_admin ?? false)
  const isSuperAdmin = computed(() => user.value?.is_super_admin ?? false)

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

  return {
    user,
    token,
    isLoading,
    error,
    isLoggedIn,
    isAdmin,
    isSuperAdmin,
    loadStoredUser,
    login,
    logout,
    refreshUserInfo
  }
})
