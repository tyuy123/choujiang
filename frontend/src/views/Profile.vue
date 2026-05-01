<template>
  <div class="profile-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">👤 个人中心</h1>
      </div>
      <div class="nav-right">
        <router-link to="/lottery" class="nav-link">返回抽奖</router-link>
        <router-link v-if="userStore.isAdmin" to="/admin" class="nav-link">后台管理</router-link>
        <button @click="handleLogout" class="logout-button">退出</button>
      </div>
    </nav>
    
    <div class="main-content">
      <div class="profile-card">
        <div class="profile-header">
          <div class="avatar">
            <span class="avatar-text">{{ userStore.user?.username?.charAt(0)?.toUpperCase() }}</span>
          </div>
          <div class="profile-info">
            <h2 class="username">{{ userStore.user?.username }}</h2>
            <p class="phone">📱 {{ userStore.user?.phone }}</p>
          </div>
        </div>
        
        <div class="diamonds-section">
          <div class="diamonds-display">
            <span class="diamonds-icon">💎</span>
            <span class="diamonds-value">{{ userStore.diamonds.toLocaleString() }}</span>
            <span class="diamonds-label">钻石</span>
          </div>
          <button class="purchase-button" @click="openPurchaseModal">
            💎 充值钻石
          </button>
          <p class="diamonds-hint">每次抽奖消耗 1,000 钻石</p>
        </div>
        
        <div class="stats-section">
          <h3 class="section-title">📊 统计信息</h3>
          <div class="stats-grid">
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalSpins }}</span>
              <span class="stat-label">抽奖次数</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalDiamondsSpent.toLocaleString() }}</span>
              <span class="stat-label">消耗钻石</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalDiamondsEarned.toLocaleString() }}</span>
              <span class="stat-label">获得钻石</span>
            </div>
          </div>
        </div>
        
        <div v-if="inviter || inviterLoading" class="inviter-section">
          <h3 class="section-title">🤝 邀请人</h3>
          <div v-if="inviterLoading" class="inviter-loading">
            <span>加载中...</span>
          </div>
          <div v-else-if="inviter" class="inviter-info">
            <div class="inviter-avatar">
              <span class="inviter-avatar-text">{{ inviter.username?.charAt(0)?.toUpperCase() }}</span>
            </div>
            <div class="inviter-detail">
              <span class="inviter-name">{{ inviter.username }}</span>
              <span class="inviter-hint">您是通过邀请码注册</span>
            </div>
          </div>
          <div v-else class="no-inviter">
            <span class="no-inviter-text">暂无邀请人</span>
          </div>
        </div>
      </div>
      
      <div class="history-card">
        <h3 class="section-title">🎫 抽奖记录</h3>
        
        <div v-if="lotteryRecords.length === 0" class="empty-state">
          <p>暂无抽奖记录</p>
          <router-link to="/lottery" class="go-lottery">去抽奖</router-link>
        </div>
        
        <div v-else class="history-list">
          <div 
            v-for="record in lotteryRecords" 
            :key="record.id" 
            class="history-item"
          >
            <div class="record-left">
              <span class="record-prize">{{ getPrizeEmoji(record.prize_name) }} {{ record.prize_name }}</span>
              <span class="record-time">{{ formatTime(record.created_at) }}</span>
            </div>
            <div class="record-right">
              <span class="record-spent">-{{ record.diamonds_spent.toLocaleString() }}</span>
              <span v-if="record.diamonds_earned > 0" class="record-earned">+{{ record.diamonds_earned.toLocaleString() }}</span>
            </div>
          </div>
        </div>
        
        <div v-if="hasMoreRecords" class="load-more">
          <button 
            @click="loadMoreRecords" 
            :disabled="isLoadingRecords"
            class="load-button"
          >
            {{ isLoadingRecords ? '加载中...' : '加载更多' }}
          </button>
        </div>
      </div>
    </div>
    
    <PurchaseDiamondsModal 
      v-model:visible="showPurchaseModal"
      @success="handlePurchaseSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { LotteryRecord as LotteryRecordType } from '../types'
import PurchaseDiamondsModal from '../components/PurchaseDiamondsModal.vue'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const lotteryRecords = ref<LotteryRecordType[]>([])
const isLoadingRecords = ref(false)
const currentPage = ref(1)
const hasMoreRecords = ref(true)
const showPurchaseModal = ref(false)
const inviter = ref<{ id: number; username: string } | null>(null)
const inviterLoading = ref(false)

const lotteryStats = computed(() => {
  const totalSpins = lotteryRecords.value.length
  const totalDiamondsSpent = lotteryRecords.value.reduce((sum, r) => sum + r.diamonds_spent, 0)
  const totalDiamondsEarned = lotteryRecords.value.reduce((sum, r) => sum + r.diamonds_earned, 0)
  return {
    totalSpins,
    totalDiamondsSpent,
    totalDiamondsEarned
  }
})

const getStarStyle = (i: number) => {
  const left = Math.random() * 100
  const top = Math.random() * 100
  const delay = Math.random() * 3
  const size = Math.random() * 3 + 1
  return {
    left: `${left}%`,
    top: `${top}%`,
    animationDelay: `${delay}s`,
    width: `${size}px`,
    height: `${size}px`
  }
}

const prizeEmojis: { [key: string]: string } = {
  '苹果手机': '📱',
  '华为手机': '📲',
  '苹果笔记本电脑': '💻',
  '1000元现金': '💰',
  '布娃娃': '🧸',
  '赛车玩具': '🏎️',
  '水杯': '🥤',
  '手链': '📿',
  '羽绒服': '🧥',
  '1000钻石': '💎'
}

const getPrizeEmoji = (prizeName: string) => {
  return prizeEmojis[prizeName] || '🎁'
}

const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

const openPurchaseModal = () => {
  showPurchaseModal.value = true
}

const handlePurchaseSuccess = () => {
  userStore.refreshUserInfo()
}

const fetchLotteryRecords = async (page: number = 1, append: boolean = false) => {
  if (isLoadingRecords.value) return
  
  isLoadingRecords.value = true
  try {
    const response = await api.get('/lottery/history', {
      params: {
        page,
        page_size: 20
      }
    })
    
    const data = response.data.data
    if (append) {
      lotteryRecords.value = [...lotteryRecords.value, ...data]
    } else {
      lotteryRecords.value = data
    }
    
    hasMoreRecords.value = data.length === 20
  } catch (err) {
    console.error('Failed to fetch lottery records:', err)
  } finally {
    isLoadingRecords.value = false
  }
}

const loadMoreRecords = () => {
  currentPage.value += 1
  fetchLotteryRecords(currentPage.value, true)
}

const fetchInviter = async () => {
  inviterLoading.value = true
  try {
    const response = await api.get('/invite/inviter')
    if (response.data.success && response.data.data) {
      inviter.value = response.data.data
    }
  } catch (err) {
    console.error('Failed to fetch inviter:', err)
  } finally {
    inviterLoading.value = false
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

onMounted(() => {
  fetchLotteryRecords()
  fetchInviter()
})
</script>

<style scoped>
.profile-container {
  position: relative;
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  z-index: 1;
}

.stars-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.star {
  position: absolute;
  background: white;
  border-radius: 50%;
  animation: twinkle 2s infinite alternate;
}

@keyframes twinkle {
  0% {
    opacity: 0.3;
    transform: scale(1);
  }
  100% {
    opacity: 1;
    transform: scale(1.2);
  }
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 30px;
  background: rgba(26, 26, 46, 0.9);
  border-bottom: 2px solid rgba(255, 215, 0, 0.3);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  font-size: 1.5rem;
  color: #ffd700;
  margin: 0;
  letter-spacing: 1px;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.nav-link {
  color: #e0e0e0;
  text-decoration: none;
  padding: 8px 15px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

.logout-button {
  padding: 8px 20px;
  background: transparent;
  color: #ff6b6b;
  border: 1px solid rgba(255, 107, 107, 0.5);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.logout-button:hover {
  background: rgba(255, 107, 107, 0.1);
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px 20px;
  gap: 20px;
}

.profile-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 500px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
  padding-bottom: 25px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.4);
}

.avatar-text {
  font-size: 2.5rem;
  font-weight: bold;
  color: #1a1a2e;
}

.profile-info h2 {
  color: #fff;
  font-size: 1.5rem;
  margin-bottom: 5px;
}

.profile-info .phone {
  color: #a0a0a0;
  font-size: 0.95rem;
}

.diamonds-section {
  text-align: center;
  margin-bottom: 25px;
  padding: 20px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
  border-radius: 15px;
  border: 1px solid rgba(102, 126, 234, 0.3);
}

.diamonds-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 15px;
}

.diamonds-icon {
  font-size: 1.5rem;
}

.diamonds-value {
  font-size: 2.5rem;
  font-weight: bold;
  color: #ffd700;
}

.diamonds-label {
  color: #e0e0e0;
  font-size: 1rem;
}

.purchase-button {
  padding: 10px 30px;
  font-size: 1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 10px;
}

.purchase-button:hover {
  transform: scale(1.05);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.diamonds-hint {
  color: #a0a0a0;
  font-size: 0.85rem;
}

.section-title {
  color: #ffd700;
  font-size: 1.2rem;
  margin-bottom: 15px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #fff;
}

.stat-label {
  color: #a0a0a0;
  font-size: 0.85rem;
  margin-top: 5px;
}

.history-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 600px;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #a0a0a0;
}

.empty-state p {
  margin-bottom: 20px;
}

.go-lottery {
  display: inline-block;
  padding: 10px 30px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  text-decoration: none;
  border-radius: 25px;
  font-weight: bold;
  transition: all 0.3s ease;
}

.go-lottery:hover {
  transform: scale(1.05);
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  transition: all 0.3s ease;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

.record-left {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.record-prize {
  color: #fff;
  font-size: 1rem;
}

.record-time {
  color: #a0a0a0;
  font-size: 0.8rem;
}

.record-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
}

.record-spent {
  color: #ff6b6b;
  font-weight: 500;
}

.record-earned {
  color: #22c55e;
  font-weight: 500;
}

.load-more {
  text-align: center;
  margin-top: 20px;
}

.load-button {
  padding: 12px 40px;
  background: transparent;
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.5);
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.95rem;
}

.load-button:hover:not(:disabled) {
  background: rgba(255, 215, 0, 0.1);
}

.load-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.inviter-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.inviter-loading {
  text-align: center;
  padding: 20px;
  color: #a0a0a0;
}

.inviter-info {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.2);
}

.inviter-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
}

.inviter-avatar-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fff;
}

.inviter-detail {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.inviter-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #fff;
}

.inviter-hint {
  font-size: 0.85rem;
  color: #a0a0a0;
}

.no-inviter {
  padding: 20px;
  text-align: center;
  background: rgba(255, 255, 255, 0.02);
  border-radius: 12px;
}

.no-inviter-text {
  color: #666;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 15px;
    padding: 15px 20px;
  }
  
  .nav-right {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .logo {
    font-size: 1.2rem;
  }
  
  .profile-card,
  .history-card {
    padding: 20px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-item {
    flex-direction: row;
    justify-content: space-between;
  }
}
</style>
