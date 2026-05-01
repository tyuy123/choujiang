import { defineStore } from 'pinia'
import { ref } from 'vue'
import { JackpotNotice } from '../types'
import api from '../api'

export const useJackpotNoticeStore = defineStore('jackpotNotice', () => {
  const notices = ref<JackpotNotice[]>([])
  const latestId = ref<number>(0)
  const isPolling = ref(false)
  let pollingTimer: ReturnType<typeof setInterval> | null = null

  const addNotice = (notice: JackpotNotice) => {
    const existing = notices.value.find(n => n.id === notice.id)
    if (!existing) {
      notices.value.push(notice)
    }
  }

  const fetchNewNotices = async () => {
    try {
      const response = await api.get('/jackpot-notices', {
        params: {
          last_id: latestId.value,
          limit: 10
        }
      })
      
      const data = response.data
      if (data.notices && data.notices.length > 0) {
        data.notices.forEach((notice: JackpotNotice) => {
          addNotice(notice)
        })
        
        if (data.latest_id) {
          latestId.value = data.latest_id
        }
      }
    } catch (err) {
      console.error('Failed to fetch jackpot notices:', err)
    }
  }

  const startPolling = () => {
    if (isPolling.value) return
    
    isPolling.value = true
    fetchNewNotices()
    
    pollingTimer = setInterval(() => {
      fetchNewNotices()
    }, 5000)
  }

  const stopPolling = () => {
    if (pollingTimer) {
      clearInterval(pollingTimer)
      pollingTimer = null
    }
    isPolling.value = false
  }

  const clearNotices = () => {
    notices.value = []
  }

  return {
    notices,
    latestId,
    isPolling,
    addNotice,
    fetchNewNotices,
    startPolling,
    stopPolling,
    clearNotices
  }
})
