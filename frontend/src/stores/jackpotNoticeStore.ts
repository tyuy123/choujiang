import { defineStore } from 'pinia'
import { ref } from 'vue'
import { JackpotNotice } from '../types'
import api from '../api'

export const useJackpotNoticeStore = defineStore('jackpotNotice', () => {
  const notices = ref<JackpotNotice[]>([])
  const latestId = ref<number>(0)
  const displayedIds = ref<Set<number>>(new Set())
  const isPolling = ref(false)
  let pollingTimer: ReturnType<typeof setInterval> | null = null

  const addNotice = (notice: JackpotNotice) => {
    const existing = notices.value.find(n => n.id === notice.id)
    if (!existing) {
      notices.value.push(notice)
    }
  }

  const markAsDisplayed = (noticeId: number) => {
    displayedIds.value.add(noticeId)
    if (noticeId > latestId.value) {
      latestId.value = noticeId
    }
  }

  const isDisplayed = (noticeId: number) => {
    return displayedIds.value.has(noticeId)
  }

  const fetchNewNotices = async () => {
    try {
      const response = await api.get('/jackpot-notices', {
        params: {
          last_id: latestId.value,
          limit: 20
        }
      })
      
      const data = response.data
      if (data.notices && data.notices.length > 0) {
        let hasNewNotice = false
        data.notices.forEach((notice: JackpotNotice) => {
          const existing = notices.value.find(n => n.id === notice.id)
          if (!existing && !displayedIds.value.has(notice.id)) {
            notices.value.push(notice)
            hasNewNotice = true
          }
        })
        
        if (data.latest_id && data.latest_id > latestId.value) {
          latestId.value = data.latest_id
        }
      }
    } catch (err) {
      console.error('Failed to fetch jackpot notices:', err)
    }
  }

  const getUndisplayedNotices = () => {
    return notices.value.filter(n => !displayedIds.value.has(n.id))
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
    displayedIds,
    isPolling,
    addNotice,
    markAsDisplayed,
    isDisplayed,
    fetchNewNotices,
    getUndisplayedNotices,
    startPolling,
    stopPolling,
    clearNotices
  }
})
