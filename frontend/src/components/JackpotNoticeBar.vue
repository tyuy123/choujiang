<template>
  <Transition name="slide-down">
    <div v-if="showNotice" class="jackpot-barrier">
      <div class="jackpot-content">
        <div class="jackpot-icon">🎉</div>
        <div class="jackpot-text">
          <span class="username">{{ currentNotice?.username }}</span>
          <span class="text">在</span>
          <span class="lottery-type">{{ currentNotice?.lottery_type_name || '抽奖' }}</span>
          <span class="text">中获得</span>
          <span class="prize-emoji">{{ currentNotice?.prize_emoji || '🎁' }}</span>
          <span class="prize-name">{{ currentNotice?.prize_name }}</span>
          <span class="text">！</span>
        </div>
        <button class="close-btn" @click="closeCurrentNotice">
          ✕
        </button>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useJackpotNoticeStore } from '../stores/jackpotNoticeStore'
import { useUserStore } from '../stores/userStore'
import { JackpotNotice } from '../types'

const jackpotStore = useJackpotNoticeStore()
const userStore = useUserStore()

const showNotice = ref(false)
const currentNotice = ref<JackpotNotice | null>(null)
const noticeQueue = ref<JackpotNotice[]>([])
const processingIds = ref<Set<number>>(new Set())

let displayTimer: ReturnType<typeof setTimeout> | null = null
let checkInterval: ReturnType<typeof setInterval> | null = null

const showNextNotice = () => {
  if (showNotice.value) return
  if (noticeQueue.value.length === 0) return
  
  const nextNotice = noticeQueue.value.shift()
  if (!nextNotice) return
  
  if (jackpotStore.isDisplayed(nextNotice.id)) {
    showNextNotice()
    return
  }
  
  currentNotice.value = nextNotice
  showNotice.value = true
  
  if (displayTimer) {
    clearTimeout(displayTimer)
  }
  
  displayTimer = setTimeout(() => {
    closeCurrentNotice()
  }, 8000)
}

const closeCurrentNotice = () => {
  if (currentNotice.value) {
    jackpotStore.markAsDisplayed(currentNotice.value.id)
    processingIds.value.delete(currentNotice.value.id)
  }
  
  showNotice.value = false
  currentNotice.value = null
  
  if (displayTimer) {
    clearTimeout(displayTimer)
    displayTimer = null
  }
  
  setTimeout(() => {
    showNextNotice()
  }, 500)
}

const checkNewNotices = () => {
  if (!userStore.isLoggedIn) return
  
  const undisplayed = jackpotStore.getUndisplayedNotices()
  
  undisplayed.forEach(notice => {
    if (!processingIds.value.has(notice.id)) {
      processingIds.value.add(notice.id)
      noticeQueue.value.push(notice)
    }
  })
  
  if (!showNotice.value && noticeQueue.value.length > 0) {
    showNextNotice()
  }
}

onMounted(() => {
  jackpotStore.startPolling()
  checkNewNotices()
  
  checkInterval = setInterval(() => {
    checkNewNotices()
  }, 2000)
})

onUnmounted(() => {
  if (displayTimer) {
    clearTimeout(displayTimer)
  }
  if (checkInterval) {
    clearInterval(checkInterval)
  }
  jackpotStore.stopPolling()
})

watch(() => jackpotStore.notices, () => {
  checkNewNotices()
}, { deep: true })
</script>

<style scoped>
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.5s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
  transform: translateY(-100%);
  opacity: 0;
}

.jackpot-barrier {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 9999;
  background: linear-gradient(90deg, #ff416c 0%, #ff4b2b 25%, #f7971e 50%, #ffd200 75%, #ff416c 100%);
  background-size: 400% 400%;
  animation: gradientShift 3s ease infinite;
  box-shadow: 0 4px 20px rgba(255, 75, 43, 0.5);
  border-bottom: 3px solid #ffd700;
}

@keyframes gradientShift {
  0% {
    background-position: 0% 50%;
  }
  50% {
    background-position: 100% 50%;
  }
  100% {
    background-position: 0% 50%;
  }
}

.jackpot-content {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 20px;
  position: relative;
}

.jackpot-icon {
  font-size: 2rem;
  margin-right: 15px;
  animation: bounce 1s ease infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-5px) rotate(10deg);
  }
}

.jackpot-text {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
  font-size: 1.1rem;
  color: #fff;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.username {
  color: #ffd700;
  font-weight: bold;
  font-size: 1.2rem;
}

.lottery-type {
  color: #fffacd;
  font-weight: bold;
}

.prize-emoji {
  font-size: 1.5rem;
  animation: pulse 0.8s ease infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.2);
  }
}

.prize-name {
  color: #ffd700;
  font-weight: bold;
  font-size: 1.2rem;
  padding: 4px 12px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 20px;
  border: 2px solid #ffd700;
}

.text {
  color: #fff;
}

.close-btn {
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  color: #fff;
  font-size: 1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.5);
  transform: translateY(-50%) scale(1.1);
}

@media (max-width: 768px) {
  .jackpot-content {
    padding: 10px 15px;
    padding-right: 45px;
  }
  
  .jackpot-icon {
    font-size: 1.5rem;
    margin-right: 10px;
  }
  
  .jackpot-text {
    font-size: 0.9rem;
    gap: 4px;
  }
  
  .username,
  .prize-name {
    font-size: 1rem;
  }
  
  .prize-emoji {
    font-size: 1.2rem;
  }
  
  .close-btn {
    right: 10px;
    width: 24px;
    height: 24px;
    font-size: 0.9rem;
  }
}
</style>
