<template>
  <div class="lottery-detail-container">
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
        <router-link to="/lottery-list" class="back-link">
          <span class="back-icon">←</span>
          <span>返回抽奖列表</span>
        </router-link>
      </div>
      <div class="nav-center">
        <h1 class="logo glow-text">
          {{ lotteryType?.name || '抽奖' }}
        </h1>
        <button class="ranking-button" @click="showRankingModal = true">
          🏆 排行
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
      <div v-if="loading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>
      
      <div v-else-if="!lotteryType" class="error-state">
        <span class="error-icon">❌</span>
        <h3 class="error-title">抽奖不存在</h3>
        <p class="error-text">该抽奖可能已被移除或不存在</p>
        <router-link to="/lottery-list" class="glow-button back-button">
          返回抽奖列表
        </router-link>
      </div>
      
      <div v-else class="game-container">
        <div class="game-title">
          <p class="subtitle">
            点击抽奖，赢取豪华大礼！每次消耗 
            <span class="highlight">{{ spinCost.toLocaleString() }}</span> 钻石
          </p>
          <p class="description">{{ lotteryType.description }}</p>
        </div>
        
        <div class="game-area">
          <template v-if="lotteryType.type_code === 'wheel'">
            <div class="wheel-wrapper">
              <LotteryWheel 
                :prizes="prizes"
                :is-spinning="isSpinning"
                :rotation="rotation"
                @spin-start="handleSpinStart"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'grid'">
            <div class="grid-wrapper">
              <LotteryGrid 
                :prizes="prizes"
                :is-spinning="isSpinning"
                :winning-index="winningIndex"
                @spin-start="handleSpinStart"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'slot'">
            <div class="slot-wrapper">
              <LotterySlot 
                :prizes="prizes"
                :lottery-type="lotteryType"
                :is-spinning="isSpinning"
                :winning-index="winningIndex"
                @spin-start="handleSpinStart"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'card'">
            <div class="card-wrapper">
              <LotteryCard 
                ref="cardRef"
                :prizes="prizes"
                :is-spinning="isSpinning"
                :winning-prize-id="winningPrizeId"
                @spin-start="handleSpinStart"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'hammer'">
            <div class="hammer-wrapper">
              <LotteryHammer 
                ref="hammerRef"
                :prizes="prizes"
                :is-spinning="isSpinning"
                :winning-prize-id="winningPrizeId"
                @spin-start="handleSpinStart"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'scratch'">
            <div class="scratch-wrapper">
              <LotteryScratch 
                :prizes="prizes"
                :is-spinning="scratchSpinning"
                :winning-prize-id="winningPrizeId"
                @spin-start="handleScratchStart"
                @spin-complete="handleScratchComplete"
              />
            </div>
          </template>
          
          <template v-else-if="lotteryType.type_code === 'box'">
            <div class="box-wrapper">
              <LotteryBox 
                ref="boxRef"
                :prizes="prizes"
                :is-spinning="boxSpinning"
                :winning-prize-id="winningPrizeId"
                @spin-start="handleBoxStart"
                @spin-end="handleBoxComplete"
              />
            </div>
          </template>
          
          <template v-else>
            <div class="unsupported-type">
              <span class="type-icon">🎁</span>
              <p class="type-text">暂不支持的抽奖类型</p>
            </div>
          </template>
        </div>
        
        <div v-if="lotteryType.type_code !== 'scratch' && lotteryType.type_code !== 'box'" class="control-panel">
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
            v-if="userStore.isLoggedIn && userStore.diamonds < spinCost && !isSpinning"
            class="purchase-shortcut glow-button"
            @click="openPurchaseModal"
          >
            💎 钻石不足？立即充值
          </button>
        </div>
        
        <div v-if="lotteryType.type_code === 'scratch'" class="scratch-info">
          <p class="scratch-info-text">
            🎫 用鼠标或手指涂抹刮开覆盖层，每次消耗 <span class="highlight">{{ spinCost.toLocaleString() }}</span> 钻石
          </p>
          <button 
            v-if="userStore.isLoggedIn && userStore.diamonds < spinCost && !scratchSpinning"
            class="purchase-shortcut glow-button"
            @click="openPurchaseModal"
          >
            💎 钻石不足？立即充值
          </button>
        </div>
        
        <div v-if="lotteryType.type_code === 'box'" class="box-info">
          <p class="box-info-text">
            🎁 点击抽奖箱开始摇晃，随机抽取幸运球，每次消耗 <span class="highlight">{{ spinCost.toLocaleString() }}</span> 钻石
          </p>
          <button 
            v-if="userStore.isLoggedIn && userStore.diamonds < spinCost && !boxSpinning"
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
    
    <MysteryPrizeModal
      v-model:visible="showMysteryPrize"
      :duplicate-prize-name="duplicatePrizeName"
      @confirm="handleMysteryPrizeConfirm"
    />
    
    <PurchaseDiamondsModal 
      v-model:visible="showPurchaseModal"
      @success="handlePurchaseSuccess"
    />
    
    <LoginModal 
      v-model:visible="showLoginModal"
      @success="handleLoginSuccess"
    />
    
    <TypeRankingModal 
      v-model:visible="showRankingModal" 
      :lottery-type-id="lotteryType?.id || null"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import LotteryWheel from '../components/LotteryWheel.vue'
import LotteryGrid from '../components/LotteryGrid.vue'
import LotterySlot from '../components/LotterySlot.vue'
import LotteryCard from '../components/LotteryCard.vue'
import LotteryHammer from '../components/LotteryHammer.vue'
import LotteryScratch from '../components/LotteryScratch.vue'
import LotteryBox from '../components/LotteryBox.vue'
import PurchaseDiamondsModal from '../components/PurchaseDiamondsModal.vue'
import BatchLotteryResult from '../components/BatchLotteryResult.vue'
import JackpotNotice from '../components/JackpotNotice.vue'
import MysteryPrizeModal from '../components/MysteryPrizeModal.vue'
import LoginModal from '../components/LoginModal.vue'
import TypeRankingModal from '../components/TypeRankingModal.vue'
import { 
  Prize, 
  LotteryType,
  LotteryResult as LotteryResultType,
  BatchLotteryResult as BatchLotteryResultType
} from '../types'
import api from '../api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const lotteryType = ref<LotteryType | null>(null)
const loading = ref(true)
const prizes = ref<Prize[]>([])
const showRankingModal = ref(false)

const spinCost = computed(() => lotteryType.value?.cost_per_spin || 1000)

const isSpinning = ref(false)
const rotation = ref(0)
const winningIndex = ref(-1)
const winningPrizeId = ref(0)
const currentSpinCount = ref(1)

const cardRef = ref<InstanceType<typeof LotteryCard> | null>(null)
const hammerRef = ref<InstanceType<typeof LotteryHammer> | null>(null)
const scratchSpinning = ref(false)
const boxRef = ref<InstanceType<typeof LotteryBox> | null>(null)
const boxSpinning = ref(false)

const showSingleResult = ref(false)
const showBatchResult = ref(false)
const showPurchaseModal = ref(false)
const showLoginModal = ref(false)
const pendingSpinCount = ref<number | null>(null)
const resultPrize = ref<Prize | null>(null)
const lastWonIndex = ref(-1)
const diamondsEarned = ref(0)
const batchResult = ref<BatchLotteryResultType | null>(null)

const showJackpotNotice = ref(false)
const jackpotUsername = ref('')
const jackpotPrizeName = ref('')

const showMysteryPrize = ref(false)
const duplicatePrizeName = ref('')

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const findDuplicatePrize = (prizes: { prize_id: number; prize_name: string }[]): { hasDuplicate: boolean; duplicateName: string } => {
  console.log('=== 检测重复奖品 ===')
  console.log('奖品列表:', prizes.map(p => ({ id: p.prize_id, name: p.prize_name })))
  
  const prizeCount: Record<number, { count: number; name: string }> = {}
  
  for (const prize of prizes) {
    console.log(`检查奖品: id=${prize.prize_id}, name=${prize.prize_name}`)
    
    if (prizeCount[prize.prize_id]) {
      prizeCount[prize.prize_id].count++
      console.log(`找到重复! id=${prize.prize_id}, name=${prize.prize_name}, count=${prizeCount[prize.prize_id].count}`)
      
      if (prizeCount[prize.prize_id].count >= 2) {
        console.log('触发神秘大奖!')
        return {
          hasDuplicate: true,
          duplicateName: prize.prize_name
        }
      }
    } else {
      prizeCount[prize.prize_id] = {
        count: 1,
        name: prize.prize_name
      }
      console.log(`新增奖品计数: id=${prize.prize_id}, name=${prize.prize_name}`)
    }
  }
  
  console.log('没有找到重复奖品')
  console.log('最终计数:', prizeCount)
  
  return {
    hasDuplicate: false,
    duplicateName: ''
  }
}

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

const fetchLotteryType = async () => {
  try {
    const typeId = parseInt(route.params.id as string)
    if (isNaN(typeId)) {
      loading.value = false
      return
    }
    
    loading.value = true
    const response = await api.get<LotteryType>(`/lottery-types/${typeId}`)
    lotteryType.value = response.data
  } catch (err) {
    console.error('Failed to fetch lottery type:', err)
  } finally {
    loading.value = false
  }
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
  if (!userStore.isLoggedIn) {
    showLoginModal.value = true
    return
  }
  showPurchaseModal.value = true
}

const handlePurchaseSuccess = () => {
  userStore.refreshUserInfo()
}

const startSpin = (count: number) => {
  if (isSpinning.value) return
  
  if (!userStore.isLoggedIn) {
    pendingSpinCount.value = count
    showLoginModal.value = true
    return
  }
  
  const totalCost = spinCost.value * count
  if (userStore.diamonds < totalCost) return
  
  currentSpinCount.value = count
  handleSpinStart()
}

const handleLoginSuccess = () => {
  userStore.refreshUserInfo()
  
  if (pendingSpinCount.value !== null) {
    const count = pendingSpinCount.value
    pendingSpinCount.value = null
    currentSpinCount.value = count
    
    setTimeout(() => {
      handleSpinStart()
    }, 300)
  }
}

const handleSpinStart = async () => {
  if (isSpinning.value || prizes.value.length === 0) return
  
  if (!userStore.isLoggedIn) {
    pendingSpinCount.value = currentSpinCount.value || 1
    showLoginModal.value = true
    return
  }
  
  const count = currentSpinCount.value
  const totalCost = spinCost.value * count
  
  if (userStore.diamonds < totalCost) {
    alert('钻石不足')
    return
  }
  
  isSpinning.value = true
  lastWonIndex.value = -1
  winningIndex.value = -1
  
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
  const response = await api.post<LotteryResultType>('/lottery/spin', null, {
    params: {
      lottery_type_id: lotteryType.value?.id
    }
  })
  const result = response.data
  
  const prizeIndex = prizes.value.findIndex(p => p.id === result.prize_id)
  
  if (lotteryType.value?.type_code === 'wheel') {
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
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.is_jackpot && resultPrize.value) {
        showJackpot(userStore.user?.username || '', resultPrize.value.name)
      }
      
      showSingleResult.value = true
    }, 4200)
  } else if (lotteryType.value?.type_code === 'grid') {
    winningIndex.value = prizeIndex
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.is_jackpot && resultPrize.value) {
        showJackpot(userStore.user?.username || '', resultPrize.value.name)
      }
      
      showSingleResult.value = true
    }, 3500)
  } else if (lotteryType.value?.type_code === 'slot') {
    winningIndex.value = prizeIndex
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.is_jackpot && resultPrize.value) {
        showJackpot(userStore.user?.username || '', resultPrize.value.name)
      }
      
      showSingleResult.value = true
    }, 4500)
  } else if (lotteryType.value?.type_code === 'card') {
    winningPrizeId.value = result.prize_id
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.is_jackpot && resultPrize.value) {
        showJackpot(userStore.user?.username || '', resultPrize.value.name)
      }
      
      showSingleResult.value = true
    }, 2000)
  } else if (lotteryType.value?.type_code === 'hammer') {
    winningPrizeId.value = result.prize_id
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.is_jackpot && resultPrize.value) {
        showJackpot(userStore.user?.username || '', resultPrize.value.name)
      }
      
      showSingleResult.value = true
    }, 2000)
  }
}

const handleScratchStart = async () => {
  if (!userStore.isLoggedIn) {
    pendingSpinCount.value = 1
    showLoginModal.value = true
    return
  }
  
  const totalCost = spinCost.value
  
  if (userStore.diamonds < totalCost) {
    alert('钻石不足')
    return
  }
  
  scratchSpinning.value = true
  
  try {
    const response = await api.post<LotteryResultType>('/lottery/spin', null, {
      params: {
        lottery_type_id: lotteryType.value?.id
      }
    })
    const result = response.data
    
    winningPrizeId.value = result.prize_id
    const prizeIndex = prizes.value.findIndex(p => p.id === result.prize_id)
    
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
  } catch (err: any) {
    scratchSpinning.value = false
    alert(err.response?.data?.detail || '抽奖失败，请稍后重试')
  }
}

const handleScratchComplete = (prizeId: number) => {
  scratchSpinning.value = false
  
  const prize = prizes.value.find(p => p.id === prizeId)
  if (prize) {
    resultPrize.value = prize
    
    if (checkIsJackpot(prize.name)) {
      showJackpot(userStore.user?.username || '', prize.name)
    }
  }
  
  setTimeout(() => {
    showSingleResult.value = true
  }, 500)
}

const handleBoxStart = async () => {
  if (!userStore.isLoggedIn) {
    pendingSpinCount.value = 1
    showLoginModal.value = true
    return
  }
  
  const totalCost = spinCost.value
  
  if (userStore.diamonds < totalCost) {
    alert('钻石不足')
    return
  }
  
  boxSpinning.value = true
  
  try {
    const response = await api.post<LotteryResultType>('/lottery/spin', null, {
      params: {
        lottery_type_id: lotteryType.value?.id
      }
    })
    const result = response.data
    
    winningPrizeId.value = result.prize_id
    const prizeIndex = prizes.value.findIndex(p => p.id === result.prize_id)
    
    lastWonIndex.value = prizeIndex
    resultPrize.value = prizes.value[prizeIndex] || null
    diamondsEarned.value = result.diamonds_earned
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
  } catch (err: any) {
    boxSpinning.value = false
    alert(err.response?.data?.detail || '抽奖失败，请稍后重试')
  }
}

const handleBoxComplete = () => {
  boxSpinning.value = false
  
  if (resultPrize.value) {
    if (checkIsJackpot(resultPrize.value.name)) {
      showJackpot(userStore.user?.username || '', resultPrize.value.name)
    }
  }
  
  setTimeout(() => {
    showSingleResult.value = true
  }, 500)
}

const checkIsJackpot = (prizeName: string): boolean => {
  const jackpotPrizes = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]
  return jackpotPrizes.includes(prizeName)
}

const handleBatchSpin = async (count: number) => {
  console.log('=== 开始批量抽奖 ===')
  console.log('抽奖类型:', lotteryType.value?.type_code)
  console.log('抽奖次数:', count)
  
  const response = await api.post<BatchLotteryResultType>('/lottery/batch-spin', {
    count: count
  }, {
    params: {
      lottery_type_id: lotteryType.value?.id
    }
  })
  const result = response.data
  
  console.log('抽奖结果:', result)
  
  const firstPrize = result.prizes[0]
  const prizeIndex = prizes.value.findIndex(p => p.id === firstPrize.prize_id)
  
  console.log('第一个奖品:', firstPrize)
  console.log('所有奖品:', result.prizes)
  
  const duplicateCheck = findDuplicatePrize(result.prizes)
  console.log('重复检测结果:', duplicateCheck)
  
  if (lotteryType.value?.type_code === 'wheel') {
    const segmentAngle = 360 / prizes.value.length
    const targetAngle = prizeIndex * segmentAngle + (segmentAngle / 2)
    
    const spins = 5 + Math.floor(Math.random() * 3)
    const currentRotation = rotation.value % 360
    const rotationNeeded = (360 * spins) + (360 - currentRotation) - targetAngle
    
    rotation.value += rotationNeeded
    batchResult.value = result
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.jackpot_prizes.length > 0) {
        const firstJackpot = result.jackpot_prizes[0]
        showJackpot(userStore.user?.username || '', firstJackpot.prize_name)
      }
      
      if (duplicateCheck.hasDuplicate) {
        duplicatePrizeName.value = duplicateCheck.duplicateName
        showMysteryPrize.value = true
      } else {
        showBatchResult.value = true
      }
    }, 4200)
  } else if (lotteryType.value?.type_code === 'grid') {
    winningIndex.value = prizeIndex
    lastWonIndex.value = prizeIndex
    batchResult.value = result
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.jackpot_prizes.length > 0) {
        const firstJackpot = result.jackpot_prizes[0]
        showJackpot(userStore.user?.username || '', firstJackpot.prize_name)
      }
      
      if (duplicateCheck.hasDuplicate) {
        duplicatePrizeName.value = duplicateCheck.duplicateName
        showMysteryPrize.value = true
      } else {
        showBatchResult.value = true
      }
    }, 3500)
  } else if (lotteryType.value?.type_code === 'slot') {
    winningIndex.value = prizeIndex
    lastWonIndex.value = prizeIndex
    batchResult.value = result
    
    userStore.updateDiamonds(result.remaining_diamonds)
    userStore.updateLotteryCount(result.remaining_lottery_count)
    
    setTimeout(() => {
      isSpinning.value = false
      
      if (result.jackpot_prizes.length > 0) {
        const firstJackpot = result.jackpot_prizes[0]
        showJackpot(userStore.user?.username || '', firstJackpot.prize_name)
      }
      
      if (duplicateCheck.hasDuplicate) {
        duplicatePrizeName.value = duplicateCheck.duplicateName
        showMysteryPrize.value = true
      } else {
        showBatchResult.value = true
      }
    }, 4500)
  }
}

const closeSingleResult = () => {
  showSingleResult.value = false
  lastWonIndex.value = -1
  diamondsEarned.value = 0
  resultPrize.value = null
  winningIndex.value = -1
  winningPrizeId.value = 0
  
  if (lotteryType.value?.type_code === 'card') {
    cardRef.value?.resetCards()
  }
  
  if (lotteryType.value?.type_code === 'hammer') {
    hammerRef.value?.resetEggs()
  }
  
  if (lotteryType.value?.type_code === 'box') {
    boxRef.value?.resetGame()
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const handleMysteryPrizeConfirm = async () => {
  try {
    const response = await api.get<LotteryType[]>('/lottery-types/all')
    const gridType = response.data.find(t => t.type_code === 'grid')
    
    if (gridType) {
      localStorage.setItem('free_spin_10', 'true')
      router.push({
        name: 'LotteryDetail',
        params: {
          id: gridType.id
        }
      })
    } else {
      router.push('/lottery-list')
    }
  } catch (err) {
    console.error('Failed to navigate to grid lottery:', err)
    router.push('/lottery-list')
  }
}

onMounted(() => {
  fetchLotteryType()
  fetchPrizes()
  userStore.refreshUserInfo()
  
  const freeSpin10 = localStorage.getItem('free_spin_10')
  if (freeSpin10 === 'true') {
    localStorage.removeItem('free_spin_10')
    setTimeout(() => {
      if (lotteryType.value?.type_code === 'grid') {
        startSpin(10)
      }
    }, 500)
  }
})

watch(() => route.params.id, () => {
  fetchLotteryType()
  lastWonIndex.value = -1
  winningIndex.value = -1
  
  const freeSpin10 = localStorage.getItem('free_spin_10')
  if (freeSpin10 === 'true') {
    localStorage.removeItem('free_spin_10')
    setTimeout(() => {
      if (lotteryType.value?.type_code === 'grid') {
        startSpin(10)
      }
    }, 500)
  }
})
</script>

<style scoped>
.lottery-detail-container {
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

.nav-left, .nav-center, .nav-right {
  display: flex;
  align-items: center;
}

.back-link {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #e0e0e0;
  text-decoration: none;
  padding: 8px 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.back-link:hover {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
}

.back-icon {
  font-size: 1.1rem;
}

.logo {
  font-size: 1.4rem;
  color: #ffd700;
  margin: 0;
  letter-spacing: 1px;
}

.ranking-button {
  margin-left: 15px;
  padding: 6px 14px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #ffd700;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.ranking-button:hover {
  background: rgba(255, 215, 0, 0.2);
  border-color: rgba(255, 215, 0, 0.6);
  box-shadow: 0 0 10px rgba(255, 215, 0, 0.2);
}

.nav-right {
  gap: 20px;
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
  padding: 20px;
  z-index: 1;
}

.loading-state, .error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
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

.error-icon {
  font-size: 5rem;
}

.error-title {
  font-size: 1.5rem;
  color: #ff6b6b;
  margin: 0;
}

.error-text {
  color: #a0a0a0;
  margin: 0;
}

.back-button {
  padding: 12px 30px;
  border-radius: 25px;
  text-decoration: none;
  font-weight: 600;
}

.game-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.game-title {
  text-align: center;
  margin-bottom: 20px;
}

.subtitle {
  font-size: 1.1rem;
  color: #e0e0e0;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
  margin: 0 0 8px 0;
}

.highlight {
  color: #ffd700;
  font-weight: bold;
}

.description {
  color: #a0a0a0;
  font-size: 0.95rem;
  margin: 0;
}

.game-area {
  margin: 20px 0;
}

.wheel-wrapper, .grid-wrapper {
  display: flex;
  justify-content: center;
}

.unsupported-type {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  padding: 60px 80px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
}

.type-icon {
  font-size: 4rem;
}

.type-text {
  color: #a0a0a0;
  font-size: 1.1rem;
  margin: 0;
}

.control-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  margin: 20px 0;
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

@keyframes highlightPulse {
  0%, 100% {
    box-shadow: 0 0 10px rgba(255, 215, 0, 0.3);
  }
  50% {
    box-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
  }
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

.glow-button {
  position: relative;
}

.glow-button::after {
  content: '';
  position: absolute;
  top: -5px;
  left: -5px;
  right: -5px;
  bottom: -5px;
  background: linear-gradient(135deg, #ffd700, #ff8c00);
  border-radius: 20px;
  z-index: -1;
  opacity: 0;
  filter: blur(10px);
  transition: opacity 0.3s ease;
}

.glow-button:not(:disabled):hover::after {
  opacity: 0.6;
}

.scratch-wrapper {
  display: flex;
  justify-content: center;
}

.scratch-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  margin-top: 20px;
  padding: 15px 30px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 15px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.scratch-info-text {
  color: #e0e0e0;
  font-size: 1.05rem;
  margin: 0;
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 15px;
    padding: 15px 20px;
  }
  
  .nav-center {
    order: -1;
  }
  
  .nav-right {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .logo {
    font-size: 1.2rem;
  }
  
  .main-content {
    padding: 15px;
  }
  
  .spin-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .spin-button {
    width: 100%;
    max-width: 250px;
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
}
</style>
