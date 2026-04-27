<template>
  <div class="lottery-container">
    <JackpotNotice
      :visible="showJackpotNotice"
      :username="jackpotUsername"
      :prize-name="jackpotPrizeName"
    />
    
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">🎰 幸运大转盘</h1>
      </div>
      <div class="nav-right">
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
      </div>
    </nav>
    
    <div class="main-content">
      <div class="game-title">
        <p class="subtitle">点击抽奖，赢取豪华大礼！每次消耗 <span class="highlight">{{ spinCost.toLocaleString() }}</span> 钻石</p>
      </div>
      
      <div class="wheel-container">
        <LotteryWheel 
          :prizes="prizes"
          :is-spinning="isSpinning"
          :rotation="rotation"
          @spin-start="handleSpinStart"
        />
      </div>
      
      <div class="control-panel">
        <div class="spin-buttons">
          <button 
            class="spin-button glow-button"
            :class="{ 'active': currentSpinCount === 1 }"
            :disabled="isSpinning || userStore.diamonds < spinCost"
            @click="startSpin(1)"
          >
            <span v-if="!isSpinning">一连抽</span>
            <span v-else>抽奖中...</span>
            <span class="spin-cost">{{ spinCost.toLocaleString() }}💎</span>
          </button>
          
          <button 
            class="spin-button glow-button"
            :class="{ 'active': currentSpinCount === 3 }"
            :disabled="isSpinning || userStore.diamonds < spinCost * 3"
            @click="startSpin(3)"
          >
            <span v-if="!isSpinning">三连抽</span>
            <span v-else>抽奖中...</span>
            <span class="spin-cost">{{ (spinCost * 3).toLocaleString() }}💎</span>
          </button>
          
          <button 
            class="spin-button glow-button"
            :class="{ 'active': currentSpinCount === 10, 'popular': true }"
            :disabled="isSpinning || userStore.diamonds < spinCost * 10"
            @click="startSpin(10)"
          >
            <span class="popular-tag">推荐</span>
            <span v-if="!isSpinning">十连抽</span>
            <span v-else>抽奖中...</span>
            <span class="spin-cost">{{ (spinCost * 10).toLocaleString() }}💎</span>
          </button>
        </div>
        
        <button 
          v-if="userStore.diamonds < spinCost && !isSpinning"
          class="purchase-shortcut glow-button"
          @click="openPurchaseModal"
        >
          💎 钻石不足？立即充值
        </button>
      </div>
      
      <div class="prize-list">
        <h3 class="prize-list-title">🎁 奖品一览</h3>
        <div class="prize-grid">
          <div 
            v-for="(prize, index) in prizes" 
            :key="index" 
            class="prize-item"
            :class="{ 'highlight': lastWonIndex === index, 'jackpot': isJackpotPrize(prize.name) }"
          >
            <span class="prize-emoji">{{ prize.emoji }}</span>
            <span class="prize-name">{{ prize.name }}</span>
            <span v-if="isJackpotPrize(prize.name)" class="jackpot-badge">大奖</span>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showSingleResult" class="result-modal">
      <div class="result-content">
        <h2 class="result-title">🎉 恭喜获得 🎉</h2>
        <div class="result-prize">
          <span class="result-emoji">{{ resultPrize?.emoji }}</span>
          <span class="result-name">{{ resultPrize?.name }}</span>
        </div>
        <div v-if="diamondsEarned > 0" class="diamonds-bonus">
          额外获得 <span class="bonus-amount">{{ diamondsEarned.toLocaleString() }}</span> 钻石！
        </div>
        <button class="close-button glow-button" @click="closeSingleResult">
          太棒了！
        </button>
      </div>
    </div>
    
    <BatchLotteryResult
      v-model:visible="showBatchResult"
      :result="batchResult"
    />
    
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
import LotteryWheel from '../components/LotteryWheel.vue'
import PurchaseDiamondsModal from '../components/PurchaseDiamondsModal.vue'
import BatchLotteryResult from '../components/BatchLotteryResult.vue'
import JackpotNotice from '../components/JackpotNotice.vue'
import { 
  Prize, 
  LotteryResult as LotteryResultType,
  BatchLotteryResult as BatchLotteryResultType
} from '../types'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const spinCost = 1000
const isSpinning = ref(false)
const rotation = ref(0)
const showSingleResult = ref(false)
const showBatchResult = ref(false)
const showPurchaseModal = ref(false)
const resultPrize = ref<Prize | null>(null)
const lastWonIndex = ref<number>(-1)
const diamondsEarned = ref(0)
const currentSpinCount = ref(1)
const batchResult = ref<BatchLotteryResultType | null>(null)

const showJackpotNotice = ref(false)
const jackpotUsername = ref('')
const jackpotPrizeName = ref('')

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const prizes = ref<Prize[]>([])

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

const isJackpotPrize = (prizeName: string): boolean => {
  return JACKPOT_PRIZES.includes(prizeName)
}

const showJackpot = (username: string, prizeName: string) => {
  jackpotUsername.value = username
  jackpotPrizeName.value = prizeName
  showJackpotNotice.value = false
  
  setTimeout(() => {
    showJackpotNotice.value = true
  }, 50)
}

const fetchPrizes = async () => {
  try {
    const response = await api.get<Prize[]>('/prizes/')
    prizes.value = response.data
  } catch (err) {
    console.error('Failed to fetch prizes:', err)
  }
}

const openPurchaseModal = () => {
  showPurchaseModal.value = true
}

const handlePurchaseSuccess = () => {
  userStore.refreshUserInfo()
}

const startSpin = (count: number) => {
  if (isSpinning.value) return
  
  const totalCost = spinCost * count
  if (userStore.diamonds < totalCost) return
  
  currentSpinCount.value = count
  handleSpinStart()
}

const handleSpinStart = async () => {
  if (isSpinning.value || prizes.value.length === 0) return
  
  const count = currentSpinCount.value
  const totalCost = spinCost * count
  
  if (userStore.diamonds < totalCost) {
    alert('钻石不足')
    return
  }
  
  isSpinning.value = true
  
  try {
    if (count === 1) {
      await handleSingleSpin()
    } else {
      await handleBatchSpin(count)
    }
  } catch (err: any) {
    isSpinning.value = false
    alert(err.response?.data?.detail || '抽奖失败，请稍后重试')
  }
}

const handleSingleSpin = async () => {
  const response = await api.post<LotteryResultType>('/lottery/spin')
  const result = response.data
  
  const prizeIndex = prizes.value.findIndex(p => p.id === result.prize_id)
  const segmentAngle = 360 / prizes.value.length
  const targetAngle = prizeIndex * segmentAngle + (segmentAngle / 2)
  
  const spins = 5 + Math.floor(Math.random() * 3)
  const currentRotation = rotation.value % 360
  const rotationNeeded = (360 * spins) + (360 - currentRotation) - targetAngle
  
  rotation.value += rotationNeeded
  lastWonIndex.value = prizeIndex
  resultPrize.value = prizes.value[prizeIndex] || null
  diamondsEarned.value = result.diamonds_earned
  
  userStore.updateDiamonds(result.remaining_diamonds)
  
  setTimeout(() => {
    isSpinning.value = false
    
    if (result.is_jackpot && resultPrize.value) {
      showJackpot(userStore.user?.username || '', resultPrize.value.name)
    }
    
    showSingleResult.value = true
  }, 4200)
}

const handleBatchSpin = async (count: number) => {
  const response = await api.post<BatchLotteryResultType>('/lottery/batch-spin', {
    count: count
  })
  const result = response.data
  
  const firstPrize = result.prizes[0]
  const prizeIndex = prizes.value.findIndex(p => p.id === firstPrize.prize_id)
  const segmentAngle = 360 / prizes.value.length
  const targetAngle = prizeIndex * segmentAngle + (segmentAngle / 2)
  
  const spins = 5 + Math.floor(Math.random() * 3)
  const currentRotation = rotation.value % 360
  const rotationNeeded = (360 * spins) + (360 - currentRotation) - targetAngle
  
  rotation.value += rotationNeeded
  batchResult.value = result
  
  userStore.updateDiamonds(result.remaining_diamonds)
  
  setTimeout(() => {
    isSpinning.value = false
    
    if (result.jackpot_prizes.length > 0) {
      const firstJackpot = result.jackpot_prizes[0]
      showJackpot(userStore.user?.username || '', firstJackpot.prize_name)
    }
    
    showBatchResult.value = true
  }, 4200)
}

const closeSingleResult = () => {
  showSingleResult.value = false
  lastWonIndex.value = -1
  diamondsEarned.value = 0
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

onMounted(() => {
  fetchPrizes()
  userStore.refreshUserInfo()
})
</script>

<style scoped>
.lottery-container {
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

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

.game-title {
  text-align: center;
  margin-bottom: 20px;
  z-index: 1;
}

.subtitle {
  font-size: 1.1rem;
  color: #e0e0e0;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}

.highlight {
  color: #ffd700;
  font-weight: bold;
}

.wheel-container {
  margin: 20px 0;
  z-index: 1;
}

.control-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  margin: 20px 0;
  z-index: 1;
}

.spin-buttons {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 15px;
}

.spin-button {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 15px 30px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: 2px solid transparent;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  min-width: 120px;
}

.spin-button:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 25px rgba(255, 215, 0, 0.6);
}

.spin-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
}

.spin-button.active {
  border-color: #fff;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
}

.spin-button.popular {
  background: linear-gradient(135deg, #ff6b6b 0%, #ff8e53 100%);
  animation: popularPulse 2s infinite;
}

@keyframes popularPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 107, 107, 0.4);
  }
  50% {
    box-shadow: 0 0 0 10px rgba(255, 107, 107, 0);
  }
}

.popular-tag {
  position: absolute;
  top: -10px;
  right: -5px;
  background: #ff4757;
  color: #fff;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 0.7rem;
  animation: tagBounce 1s infinite;
}

@keyframes tagBounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-3px);
  }
}

.spin-cost {
  font-size: 0.8rem;
  color: rgba(26, 26, 46, 0.7);
  margin-top: 3px;
}

.purchase-shortcut {
  padding: 15px 40px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #a855f7 0%, #7c3aed 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  text-transform: none;
  letter-spacing: 0;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(168, 85, 247, 0.4);
  }
  50% {
    box-shadow: 0 0 0 15px rgba(168, 85, 247, 0);
  }
}

.prize-list {
  margin-top: 30px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  width: 100%;
  max-width: 700px;
  z-index: 1;
}

.prize-list-title {
  text-align: center;
  color: #ffd700;
  font-size: 1.3rem;
  margin-bottom: 15px;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
}

.prize-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 10px;
}

.prize-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  transition: all 0.3s ease;
  position: relative;
}

.prize-item:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: translateY(-3px);
}

.prize-item.highlight {
  background: rgba(255, 215, 0, 0.2);
  border: 2px solid rgba(255, 215, 0, 0.6);
  animation: highlightPulse 1s infinite;
}

.prize-item.jackpot {
  background: linear-gradient(135deg, rgba(255, 71, 87, 0.2) 0%, rgba(255, 107, 107, 0.1) 100%);
  border: 1px solid rgba(255, 71, 87, 0.3);
}

.jackpot-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background: #ff4757;
  color: #fff;
  padding: 2px 6px;
  border-radius: 8px;
  font-size: 0.65rem;
  font-weight: bold;
}

@keyframes highlightPulse {
  0%, 100% {
    box-shadow: 0 0 10px rgba(255, 215, 0, 0.3);
  }
  50% {
    box-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
  }
}

.prize-emoji {
  font-size: 1.8rem;
}

.prize-name {
  font-size: 0.85rem;
  color: #e0e0e0;
  text-align: center;
}

.result-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  backdrop-filter: blur(5px);
}

.result-content {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  padding: 50px 60px;
  border-radius: 30px;
  text-align: center;
  box-shadow: 0 0 50px rgba(255, 215, 0, 0.5),
              0 0 100px rgba(255, 165, 0, 0.3);
  border: 3px solid rgba(255, 215, 0, 0.4);
  animation: modalPopIn 0.5s ease-out;
}

@keyframes modalPopIn {
  0% {
    transform: scale(0.5);
    opacity: 0;
  }
  70% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.result-title {
  color: #ffd700;
  font-size: 2rem;
  margin-bottom: 30px;
  text-shadow: 0 0 20px rgba(255, 215, 0, 0.8);
}

.result-prize {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.result-emoji {
  font-size: 5rem;
  animation: bounce 0.6s ease infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-20px);
  }
}

.result-name {
  font-size: 2rem;
  color: #fff;
  font-weight: bold;
  text-shadow: 0 0 15px rgba(255, 255, 255, 0.5);
}

.diamonds-bonus {
  margin-bottom: 30px;
  padding: 10px 20px;
  background: rgba(34, 197, 94, 0.1);
  border-radius: 10px;
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
  font-size: 1.1rem;
}

.bonus-amount {
  font-weight: bold;
  font-size: 1.3rem;
  color: #ffd700;
}

.close-button {
  padding: 15px 50px;
  font-size: 1.2rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  text-transform: uppercase;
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
  
  .result-content {
    padding: 40px 30px;
    margin: 20px;
  }
  
  .result-title {
    font-size: 1.5rem;
  }
  
  .result-emoji {
    font-size: 4rem;
  }
  
  .result-name {
    font-size: 1.5rem;
  }
  
  .spin-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .spin-button {
    width: 100%;
    max-width: 250px;
  }
}
</style>
