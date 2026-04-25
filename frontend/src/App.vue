<template>
  <div class="lottery-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <div class="game-title">
      <h1 class="glow-text">🎰 幸运大转盘 🎰</h1>
      <p class="subtitle">点击抽奖，赢取豪华大礼！</p>
    </div>
    
    <div class="points-display floating">
      <div class="points-badge">
        <span class="points-icon">💎</span>
        <span class="points-value">{{ points }}</span>
        <span class="points-label">积分</span>
      </div>
    </div>
    
    <div class="wheel-container">
      <LotteryWheel 
        :prizes="prizes"
        :is-spinning="isSpinning"
        :rotation="rotation"
        @spin-start="handleSpinStart"
        @spin-end="handleSpinEnd"
      />
    </div>
    
    <div class="control-panel">
      <button 
        class="spin-button glow-button"
        :disabled="isSpinning || points < spinCost"
        @click="startSpin"
      >
        <span v-if="!isSpinning">立即抽奖 ({{ spinCost }}积分/次)</span>
        <span v-else>抽奖中...</span>
      </button>
      
      <div v-if="points < spinCost && !isSpinning" class="warning-text">
        ⚠️ 积分不足，无法抽奖！
      </div>
    </div>
    
    <div class="prize-list">
      <h3 class="prize-list-title">🎁 奖品一览</h3>
      <div class="prize-grid">
        <div 
          v-for="(prize, index) in prizes" 
          :key="index" 
          class="prize-item"
          :class="{ 'highlight': lastWonIndex === index }"
        >
          <span class="prize-emoji">{{ prize.emoji }}</span>
          <span class="prize-name">{{ prize.name }}</span>
        </div>
      </div>
    </div>
    
    <div v-if="showResult" class="result-modal">
      <div class="result-content">
        <h2 class="result-title">🎉 恭喜获得 🎉</h2>
        <div class="result-prize">
          <span class="result-emoji">{{ resultPrize?.emoji }}</span>
          <span class="result-name">{{ resultPrize?.name }}</span>
        </div>
        <button class="close-button glow-button" @click="closeResult">
          太棒了！
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import LotteryWheel from './components/LotteryWheel.vue'

interface Prize {
  name: string
  emoji: string
}

const points = ref(100)
const spinCost = 10
const isSpinning = ref(false)
const rotation = ref(0)
const showResult = ref(false)
const resultPrize = ref<Prize | null>(null)
const lastWonIndex = ref<number>(-1)

const prizes = ref<Prize[]>([
  { name: '苹果手机', emoji: '📱' },
  { name: '华为手机', emoji: '📲' },
  { name: '苹果笔记本电脑', emoji: '💻' },
  { name: '1000元现金', emoji: '💰' },
  { name: '布娃娃', emoji: '🧸' },
  { name: '赛车玩具', emoji: '🏎️' },
  { name: '水杯', emoji: '🥤' },
  { name: '手链', emoji: '📿' },
  { name: '羽绒服', emoji: '🧥' },
  { name: '100积分', emoji: '🎟️' }
])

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

const startSpin = () => {
  if (isSpinning.value || points.value < spinCost) return
  
  points.value -= spinCost
  isSpinning.value = true
}

const handleSpinStart = () => {
  const randomIndex = Math.floor(Math.random() * prizes.value.length)
  const segmentAngle = 360 / prizes.value.length
  const targetAngle = randomIndex * segmentAngle + (segmentAngle / 2)
  
  const spins = 5 + Math.floor(Math.random() * 3)
  const currentRotation = rotation.value % 360
  const rotationNeeded = (360 * spins) + (360 - currentRotation) - targetAngle
  
  rotation.value += rotationNeeded
  lastWonIndex.value = randomIndex
  resultPrize.value = prizes.value[randomIndex]
  
  if (resultPrize.value.name === '100积分') {
    points.value += 100
  }
}

const handleSpinEnd = () => {
  isSpinning.value = false
  showResult.value = true
}

const closeResult = () => {
  showResult.value = false
  lastWonIndex.value = -1
}

onMounted(() => {
  console.log('欢迎来到幸运大转盘！您已获得100积分。')
})
</script>

<style scoped>
.lottery-container {
  position: relative;
  width: 100%;
  max-width: 900px;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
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

.game-title {
  text-align: center;
  margin-bottom: 20px;
  z-index: 1;
}

.game-title h1 {
  font-size: 2.5rem;
  color: #ffd700;
  margin-bottom: 10px;
  letter-spacing: 2px;
}

.subtitle {
  font-size: 1.1rem;
  color: #e0e0e0;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}

.points-display {
  margin-bottom: 20px;
  z-index: 1;
}

.points-badge {
  display: flex;
  align-items: center;
  gap: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 15px 30px;
  border-radius: 50px;
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.6),
              0 0 40px rgba(118, 75, 162, 0.4);
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.points-icon {
  font-size: 1.8rem;
}

.points-value {
  font-size: 2.5rem;
  font-weight: bold;
  color: #ffd700;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.8);
}

.points-label {
  font-size: 1.2rem;
  color: #e0e0e0;
}

.wheel-container {
  margin: 30px 0;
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

.spin-button {
  padding: 18px 50px;
  font-size: 1.3rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.spin-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
}

.warning-text {
  color: #ff6b6b;
  font-size: 1rem;
  padding: 10px 20px;
  background: rgba(255, 107, 107, 0.1);
  border-radius: 10px;
  border: 1px solid rgba(255, 107, 107, 0.3);
}

.prize-list {
  margin-top: 30px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  width: 100%;
  max-width: 600px;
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
  margin-bottom: 40px;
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
  .game-title h1 {
    font-size: 1.8rem;
  }
  
  .points-badge {
    padding: 12px 25px;
  }
  
  .points-value {
    font-size: 2rem;
  }
  
  .spin-button {
    padding: 15px 40px;
    font-size: 1.1rem;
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