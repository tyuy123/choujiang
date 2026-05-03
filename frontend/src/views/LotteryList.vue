<template>
  <div class="lottery-list-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">🎰 幸运抽奖大厅</h1>
        <button class="ranking-button" @click="showRankingModal = true">
          🏆 排行榜
        </button>
      </div>
      <div class="nav-right">
        <template v-if="userStore.isLoggedIn">
          <div class="user-lottery-count" v-if="userStore.lotteryCount > 0">
            <span class="lottery-count-icon">🎁</span>
            <span class="lottery-count-value">{{ userStore.lotteryCount.toLocaleString() }}</span>
            <span class="lottery-count-label">免费次数</span>
          </div>
          <div class="user-diamonds" @click="openPurchaseModal">
            <span class="diamonds-icon">💎</span>
            <span class="diamonds-value">{{ userStore.diamonds.toLocaleString() }}</span>
            <span class="diamonds-label">钻石</span>
            <span class="plus-icon">+</span>
          </div>
          <div class="user-info">
            <span class="username">{{ userStore.user?.username }}</span>
            <router-link v-if="userStore.isAdmin" to="/admin" class="admin-link">
              后台管理
            </router-link>
            <router-link to="/profile" class="profile-link">
              个人中心
            </router-link>
            <button @click="handleLogout" class="logout-button">
              退出
            </button>
          </div>
        </template>
        <template v-else>
          <div class="guest-buttons">
            <button @click="showLoginModal = true" class="login-button glow-button">
              登录
            </button>
            <router-link to="/register" class="register-link-button">
              注册
            </router-link>
          </div>
        </template>
      </div>
    </nav>
    
    <div class="main-content">
      <div class="page-header">
        <h2 class="page-title">选择您喜欢的抽奖方式</h2>
        <p class="page-subtitle">点击进入，赢取豪华大礼！</p>
      </div>
      
      <div class="checkin-section">
        <div class="checkin-card">
          <div class="checkin-info">
            <span class="checkin-icon">📅</span>
            <div class="checkin-text">
              <span class="checkin-title">每日签到</span>
              <span class="checkin-hint">每天签到获得 {{ diamondsReward }} 钻石和 {{ lotteryCountReward }} 次免费抽奖机会</span>
            </div>
          </div>
          <button 
            v-if="!userStore.isLoggedIn"
            class="checkin-btn disabled"
            @click="handleCheckinClick"
          >
            请先登录
          </button>
          <button 
            v-else-if="hasCheckedInToday"
            class="checkin-btn checked"
            disabled
          >
            ✅ 今日已签到
          </button>
          <button 
            v-else
            class="checkin-btn glow-button"
            @click="handleCheckin"
            :disabled="isCheckingIn"
          >
            {{ isCheckingIn ? '签到中...' : '立即签到' }}
          </button>
        </div>
      </div>
      
      <div class="lottery-grid">
        <div 
          v-for="lotteryType in lotteryTypes" 
          :key="lotteryType.id"
          class="lottery-card"
          @click="enterLottery(lotteryType)"
        >
          <div class="card-image">
            <div class="image-placeholder">
              <span class="type-emoji">{{ getTypeEmoji(lotteryType.type_code) }}</span>
            </div>
            <div class="card-overlay">
              <span class="enter-text">点击进入</span>
            </div>
          </div>
          
          <div class="card-content">
            <h3 class="card-title">{{ lotteryType.name }}</h3>
            <p class="card-description">{{ lotteryType.description || '经典抽奖玩法' }}</p>
            
            <div class="card-info">
              <div class="info-item">
                <span class="info-icon">💎</span>
                <span class="info-text">{{ lotteryType.cost_per_spin.toLocaleString() }} 钻石/次</span>
              </div>
              <div class="info-item status">
                <span class="status-badge active">可参与</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="lotteryTypes.length === 0 && !loading" class="empty-state">
        <span class="empty-icon">🎲</span>
        <p class="empty-text">暂无可用的抽奖方式</p>
      </div>
      
      <div v-if="loading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>
    </div>
    
    <PurchaseDiamondsModal 
      v-model:visible="showPurchaseModal"
      @success="handlePurchaseSuccess"
    />
    
    <LoginModal 
      v-model:visible="showLoginModal"
      @success="handleLoginSuccess"
    />
    
    <RankingModal v-model:visible="showRankingModal" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { LotteryType, CheckinStatusResponse, CheckinResponse } from '../types'
import PurchaseDiamondsModal from '../components/PurchaseDiamondsModal.vue'
import LoginModal from '../components/LoginModal.vue'
import RankingModal from '../components/RankingModal.vue'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const lotteryTypes = ref<LotteryType[]>([])
const loading = ref(true)
const showPurchaseModal = ref(false)
const showLoginModal = ref(false)
const showRankingModal = ref(false)

const hasCheckedInToday = ref(false)
const isCheckingIn = ref(false)

const diamondsReward = ref(100)
const lotteryCountReward = ref(10)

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

const getTypeEmoji = (typeCode: string): string => {
  const emojis: { [key: string]: string } = {
    'wheel': '🎡',
    'grid': '🎯',
    'slot': '🎰',
    'card': '🃏',
    'hammer': '🥚',
    'scratch': '🎫',
    'box': '📦',
  }
  return emojis[typeCode] || '🎁'
}

const fetchLotteryTypes = async () => {
  try {
    loading.value = true
    const response = await api.get<LotteryType[]>('/lottery-types/all')
    lotteryTypes.value = response.data
  } catch (err) {
    console.error('Failed to fetch lottery types:', err)
  } finally {
    loading.value = false
  }
}

const enterLottery = (lotteryType: LotteryType) => {
  router.push({
    name: 'LotteryDetail',
    params: {
      id: lotteryType.id
    }
  })
}

const openPurchaseModal = () => {
  if (!userStore.isLoggedIn) {
    showLoginModal.value = true
    return
  }
  showPurchaseModal.value = true
}

const handlePurchaseSuccess = () => {
  userStore.refreshUserInfo()
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const handleLoginSuccess = () => {
  userStore.refreshUserInfo()
}

const fetchCheckinConfig = async () => {
  try {
    const response = await api.get('/checkin/config')
    if (response.data.success) {
      diamondsReward.value = response.data.data.diamonds_reward
      lotteryCountReward.value = response.data.data.lottery_count_reward
    }
  } catch (err) {
    console.error('Failed to fetch checkin config:', err)
  }
}

const fetchCheckinStatus = async () => {
  if (!userStore.isLoggedIn) {
    hasCheckedInToday.value = false
    return
  }
  
  try {
    const response = await api.get<CheckinStatusResponse>('/checkin/status')
    if (response.data.success) {
      hasCheckedInToday.value = response.data.data.has_checked_in_today
      diamondsReward.value = response.data.data.diamonds_reward
      lotteryCountReward.value = response.data.data.lottery_count_reward
    }
  } catch (err) {
    console.error('Failed to fetch checkin status:', err)
  }
}

const handleCheckinClick = () => {
  showLoginModal.value = true
}

const handleCheckin = async () => {
  if (!userStore.isLoggedIn) {
    showLoginModal.value = true
    return
  }
  
  if (hasCheckedInToday.value || isCheckingIn.value) {
    return
  }
  
  try {
    isCheckingIn.value = true
    const response = await api.post<CheckinResponse>('/checkin')
    if (response.data.success) {
      hasCheckedInToday.value = true
      userStore.updateDiamonds(response.data.data.new_diamonds_balance)
      userStore.updateLotteryCount(response.data.data.new_lottery_count)
      alert(response.data.message)
    }
  } catch (err: any) {
    console.error('Failed to checkin:', err)
    const errorMessage = err.response?.data?.detail || '签到失败，请稍后重试'
    alert(errorMessage)
  } finally {
    isCheckingIn.value = false
  }
}

watch(
  () => userStore.isLoggedIn,
  (isLoggedIn) => {
    if (isLoggedIn) {
      fetchCheckinStatus()
    } else {
      hasCheckedInToday.value = false
    }
  }
)

onMounted(() => {
  fetchLotteryTypes()
  fetchCheckinConfig()
  userStore.refreshUserInfo().then(() => {
    if (userStore.isLoggedIn) {
      fetchCheckinStatus()
    }
  })
})
</script>

<style scoped>
.lottery-list-container {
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

.nav-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.logo {
  font-size: 1.5rem;
  color: #ffd700;
  margin: 0;
  letter-spacing: 1px;
}

.ranking-button {
  padding: 8px 18px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #ffd700;
  background: rgba(255, 215, 0, 0.1);
  border: 2px solid rgba(255, 215, 0, 0.3);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.ranking-button:hover {
  background: rgba(255, 215, 0, 0.2);
  border-color: rgba(255, 215, 0, 0.6);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.3);
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-diamonds {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 10px 20px;
  border-radius: 25px;
  box-shadow: 0 0 15px rgba(102, 126, 234, 0.5);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.user-diamonds:hover {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.7);
}

.plus-icon {
  position: absolute;
  top: -5px;
  right: -5px;
  width: 20px;
  height: 20px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 0.9rem;
  font-weight: bold;
}

.user-lottery-count {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  padding: 10px 20px;
  border-radius: 25px;
  box-shadow: 0 0 15px rgba(17, 153, 142, 0.5);
  transition: all 0.3s ease;
  animation: pulseGreen 2s ease-in-out infinite;
}

@keyframes pulseGreen {
  0%, 100% {
    box-shadow: 0 0 15px rgba(17, 153, 142, 0.5);
  }
  50% {
    box-shadow: 0 0 25px rgba(17, 153, 142, 0.8);
  }
}

.lottery-count-icon {
  font-size: 1.3rem;
}

.lottery-count-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fff;
}

.lottery-count-label {
  color: #e0e0e0;
  font-size: 0.9rem;
}

.diamonds-icon {
  font-size: 1.3rem;
}

.diamonds-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #ffd700;
}

.diamonds-label {
  color: #e0e0e0;
  font-size: 0.9rem;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  color: #e0e0e0;
  font-weight: 500;
}

.admin-link {
  color: #ffd700;
  text-decoration: none;
  padding: 8px 15px;
  border: 1px solid rgba(255, 215, 0, 0.5);
  border-radius: 20px;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.admin-link:hover {
  background: rgba(255, 215, 0, 0.1);
}

.profile-link {
  color: #e0e0e0;
  text-decoration: none;
  padding: 8px 15px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.profile-link:hover {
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

.guest-buttons {
  display: flex;
  align-items: center;
  gap: 15px;
}

.login-button {
  padding: 10px 25px;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.95rem;
}

.login-button:hover {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
}

.register-link-button {
  padding: 8px 20px;
  color: #e0e0e0;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
  text-decoration: none;
}

.register-link-button:hover {
  border-color: #ffd700;
  color: #ffd700;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px;
  z-index: 1;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2rem;
  color: #ffd700;
  margin: 0 0 10px 0;
  text-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
}

.page-subtitle {
  font-size: 1.1rem;
  color: #a0a0a0;
  margin: 0;
}

.lottery-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 30px;
  width: 100%;
  max-width: 1000px;
}

.lottery-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  border-radius: 20px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.4s ease;
  border: 2px solid rgba(255, 215, 0, 0.1);
  position: relative;
}

.lottery-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, transparent 0%, rgba(255, 215, 0, 0.05) 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
}

.lottery-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3),
              0 0 30px rgba(255, 215, 0, 0.2);
  border-color: rgba(255, 215, 0, 0.3);
}

.lottery-card:hover::before {
  opacity: 1;
}

.card-image {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.image-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
}

.type-emoji {
  font-size: 5rem;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.card-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.lottery-card:hover .card-overlay {
  opacity: 1;
}

.enter-text {
  color: #ffd700;
  font-size: 1.2rem;
  font-weight: bold;
  padding: 12px 30px;
  background: rgba(26, 26, 46, 0.9);
  border: 2px solid #ffd700;
  border-radius: 30px;
}

.card-content {
  padding: 20px;
}

.card-title {
  font-size: 1.3rem;
  color: #fff;
  margin: 0 0 8px 0;
  font-weight: 600;
}

.card-description {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin: 0 0 15px 0;
  line-height: 1.5;
}

.card-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.info-icon {
  font-size: 1rem;
}

.info-text {
  color: #e0e0e0;
  font-size: 0.9rem;
  font-weight: 500;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 600;
}

.status-badge.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 5rem;
  display: block;
  margin-bottom: 20px;
}

.empty-text {
  color: #a0a0a0;
  font-size: 1.1rem;
  margin: 0;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 3px solid rgba(255, 215, 0, 0.2);
  border-top-color: #ffd700;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading-state p {
  color: #a0a0a0;
  margin: 0;
}

.glow-text {
  animation: glowPulse 2s ease-in-out infinite;
}

@keyframes glowPulse {
  0%, 100% {
    text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
  }
  50% {
    text-shadow: 0 0 20px rgba(255, 215, 0, 0.8),
                 0 0 30px rgba(255, 140, 0, 0.5);
  }
}

.checkin-section {
  width: 100%;
  max-width: 1000px;
  margin-bottom: 30px;
}

.checkin-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  border-radius: 15px;
  padding: 20px 25px;
  border: 2px solid rgba(255, 215, 0, 0.2);
  transition: all 0.3s ease;
}

.checkin-card:hover {
  border-color: rgba(255, 215, 0, 0.4);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.1);
}

.checkin-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.checkin-icon {
  font-size: 2.5rem;
}

.checkin-text {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.checkin-title {
  font-size: 1.2rem;
  font-weight: 600;
  color: #ffd700;
}

.checkin-hint {
  font-size: 0.9rem;
  color: #a0a0a0;
}

.checkin-btn {
  padding: 12px 30px;
  font-size: 1rem;
  font-weight: 600;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.checkin-btn.glow-button {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.3);
}

.checkin-btn.glow-button:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 25px rgba(255, 215, 0, 0.5);
}

.checkin-btn.glow-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.checkin-btn.checked {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
  border: 2px solid rgba(34, 197, 94, 0.5);
  cursor: not-allowed;
}

.checkin-btn.disabled {
  background: rgba(100, 100, 100, 0.3);
  color: #888;
  border: 2px dashed rgba(255, 255, 255, 0.2);
}

.checkin-btn.disabled:hover {
  background: rgba(100, 100, 100, 0.4);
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
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .main-content {
    padding: 20px;
  }
  
  .checkin-card {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .checkin-info {
    flex-direction: column;
  }
  
  .lottery-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .card-image {
    height: 160px;
  }
  
  .type-emoji {
    font-size: 4rem;
  }
}
</style>
