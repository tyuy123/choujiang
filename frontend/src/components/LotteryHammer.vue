<template>
  <div class="hammer-wrapper">
    <div class="game-header">
      <p class="instruction">
        选择一个金蛋，用小锤子砸开，赢取惊喜奖品！
      </p>
    </div>
    
    <div class="eggs-container">
      <div 
        v-for="(egg, index) in eggPositions" 
        :key="index"
        class="egg-item"
        :class="{
          'selected': selectedEggIndex === index,
          'cracked': crackedEggs.includes(index),
          'highlight': highlightEggIndex === index,
          'disabled': isSpinning
        }"
        @click="handleEggClick(index)"
      >
        <div class="egg-inner">
          <div class="egg-shell" :class="{ 'shake': shakingIndex === index }">
            <span class="egg-emoji">🥚</span>
            <div class="hammer-cursor" v-if="hammerIndex === index">
              <span class="hammer-icon">🔨</span>
            </div>
            <div class="crack-effect" v-if="crackedEggs.includes(index) && !showingPrizes">
              <span class="crack-particles">✨✨✨</span>
            </div>
          </div>
          <div class="egg-prize" :class="{ 
            'jackpot': isJackpotPrize(getEggPrize(index)),
            'highlighted': highlightEggIndex === index && showingPrizes
          }">
            <div class="prize-content">
              <span class="prize-emoji">{{ getEggEmoji(index) }}</span>
              <span class="prize-name">{{ getEggName(index) }}</span>
              <span v-if="isJackpotPrize(getEggPrize(index))" class="jackpot-badge">大奖</span>
            </div>
          </div>
        </div>
        <span class="egg-label" v-if="!crackedEggs.includes(index)">第{{ index + 1 }}号</span>
      </div>
    </div>
    
    <div v-if="!isSpinning && selectedEggIndex === -1" class="start-hint">
      <p>选择上方任意金蛋开始抽奖</p>
      <p class="hint-small">🔨 点击金蛋即可砸开</p>
    </div>
    
    <div v-else-if="isSpinning" class="spinning-hint">
      <div class="hammer-animation">
        <span class="hammer-spin">🔨</span>
      </div>
      <p>正在砸开金蛋...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'

interface Prize {
  id: number
  name: string
  emoji: string
}

interface EggPosition {
  prizeIndex: number
}

interface Props {
  prizes: Prize[]
  isSpinning: boolean
  winningPrizeId: number
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'spin-start'): void
  (e: 'spin-end'): void
  (e: 'reset'): void
}>()

const eggCount = 6

const selectedEggIndex = ref(-1)
const crackedEggs = ref<number[]>([])
const highlightEggIndex = ref(-1)
const shakingIndex = ref(-1)
const hammerIndex = ref(-1)
const showingPrizes = ref(false)
const eggPositions = ref<EggPosition[]>([])

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const shuffleEggs = () => {
  const positions: EggPosition[] = []
  for (let i = 0; i < eggCount; i++) {
    positions.push({
      prizeIndex: i % props.prizes.length
    })
  }
  
  for (let i = positions.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [positions[i], positions[j]] = [positions[j], positions[i]]
  }
  
  eggPositions.value = positions
}

const resetEggs = () => {
  selectedEggIndex.value = -1
  crackedEggs.value = []
  highlightEggIndex.value = -1
  shakingIndex.value = -1
  hammerIndex.value = -1
  showingPrizes.value = false
  shuffleEggs()
  emit('reset')
}

const getEggPrize = (index: number): Prize | null => {
  if (index < 0 || index >= eggPositions.value.length) return null
  const prizeIdx = eggPositions.value[index]?.prizeIndex
  if (prizeIdx === undefined || prizeIdx < 0 || prizeIdx >= props.prizes.length) return null
  return props.prizes[prizeIdx] || null
}

const getEggEmoji = (index: number): string => {
  const prize = getEggPrize(index)
  return prize?.emoji || '🎁'
}

const getEggName = (index: number): string => {
  const prize = getEggPrize(index)
  return prize?.name || '神秘奖品'
}

const isJackpotPrize = (prize: Prize | null): boolean => {
  if (!prize) return false
  return JACKPOT_PRIZES.includes(prize.name)
}

const handleEggClick = (index: number) => {
  if (props.isSpinning) return
  if (crackedEggs.value.includes(index)) return
  if (selectedEggIndex.value !== -1) return
  
  selectedEggIndex.value = index
  emit('spin-start')
}

const triggerCrackAnimation = () => {
  if (selectedEggIndex.value === -1) return
  
  const winningPrize = props.prizes.find(p => p.id === props.winningPrizeId)
  
  if (winningPrize) {
    const winningPrizeIndex = props.prizes.indexOf(winningPrize)
    const currentSelectedPrizeIdx = eggPositions.value[selectedEggIndex.value]?.prizeIndex
    
    if (currentSelectedPrizeIdx !== winningPrizeIndex) {
      let swapIndex = -1
      for (let i = 0; i < eggPositions.value.length; i++) {
        if (eggPositions.value[i].prizeIndex === winningPrizeIndex) {
          swapIndex = i
          break
        }
      }
      
      if (swapIndex >= 0 && swapIndex !== selectedEggIndex.value) {
        const temp = eggPositions.value[selectedEggIndex.value].prizeIndex
        eggPositions.value[selectedEggIndex.value].prizeIndex = winningPrizeIndex
        eggPositions.value[swapIndex].prizeIndex = temp
      }
    }
  }
  
  highlightEggIndex.value = selectedEggIndex.value
  hammerIndex.value = selectedEggIndex.value
  shakingIndex.value = selectedEggIndex.value
  
  setTimeout(() => {
    crackedEggs.value.push(selectedEggIndex.value)
    hammerIndex.value = -1
    shakingIndex.value = -1
    
    setTimeout(() => {
      showingPrizes.value = true
    }, 200)
    
    const remainingIndices = Array.from({ length: eggCount }, (_, i) => i)
      .filter(i => i !== selectedEggIndex.value)
    
    let delay = 400
    remainingIndices.forEach((idx, i) => {
      setTimeout(() => {
        if (!crackedEggs.value.includes(idx)) {
          crackedEggs.value.push(idx)
        }
        
        if (i === remainingIndices.length - 1) {
          setTimeout(() => {
            emit('spin-end')
          }, 600)
        }
      }, delay)
      delay += 250
    })
    
    if (remainingIndices.length === 0) {
      setTimeout(() => {
        emit('spin-end')
      }, 600)
    }
  }, 600)
}

onMounted(() => {
  shuffleEggs()
})

watch(() => props.isSpinning, (newVal) => {
  if (newVal) {
    triggerCrackAnimation()
  }
})

watch(() => props.winningPrizeId, (newVal) => {
  if (newVal > 0) {
    highlightEggIndex.value = selectedEggIndex.value
  }
})

defineExpose({
  resetEggs
})
</script>

<style scoped>
.hammer-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.game-header {
  text-align: center;
  margin-bottom: 10px;
}

.instruction {
  color: #e0e0e0;
  font-size: 1.1rem;
  margin: 0;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.3);
}

.eggs-container {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 25px;
  padding: 20px;
}

.egg-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  width: 130px;
  cursor: pointer;
  position: relative;
}

.egg-item.disabled {
  cursor: not-allowed;
}

.egg-inner {
  position: relative;
  width: 100px;
  height: 120px;
}

.egg-shell, .egg-prize {
  position: absolute;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
  transition: all 0.3s ease;
}

.egg-shell {
  background: linear-gradient(135deg, #ffd700 0%, #ffb300 30%, #ff8c00 70%, #ff6b00 100%);
  box-shadow: 0 8px 25px rgba(255, 140, 0, 0.5),
              inset 0 -10px 20px rgba(0, 0, 0, 0.2),
              inset 0 10px 20px rgba(255, 255, 255, 0.3);
  border: 3px solid rgba(255, 255, 255, 0.4);
  z-index: 2;
}

.egg-item:hover:not(.disabled) .egg-shell {
  transform: translateY(-5px) scale(1.05);
  box-shadow: 0 15px 35px rgba(255, 140, 0, 0.7),
              0 0 30px rgba(255, 215, 0, 0.4),
              inset 0 -10px 20px rgba(0, 0, 0, 0.2),
              inset 0 10px 20px rgba(255, 255, 255, 0.3);
}

.egg-shell.shake {
  animation: eggShake 0.5s ease-in-out;
}

@keyframes eggShake {
  0%, 100% { transform: rotate(0deg); }
  10% { transform: rotate(-10deg); }
  20% { transform: rotate(10deg); }
  30% { transform: rotate(-10deg); }
  40% { transform: rotate(10deg); }
  50% { transform: rotate(-5deg); }
  60% { transform: rotate(5deg); }
}

.egg-emoji {
  font-size: 4rem;
  filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.3));
}

.egg-prize {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border: 3px solid rgba(255, 215, 0, 0.5);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.3);
  z-index: 1;
  opacity: 0;
  transform: scale(0.5);
}

.egg-prize.jackpot {
  background: linear-gradient(135deg, #2a1a2e 0%, #1e162e 100%);
  border-color: rgba(255, 71, 87, 0.6);
}

.egg-item.cracked .egg-shell {
  animation: eggCrack 0.4s ease-out forwards;
}

@keyframes eggCrack {
  0% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.15);
    opacity: 0.8;
  }
  100% {
    transform: scale(0);
    opacity: 0;
  }
}

.egg-item.cracked .egg-prize {
  animation: prizeReveal 0.6s ease-out 0.2s forwards;
}

@keyframes prizeReveal {
  0% {
    opacity: 0;
    transform: scale(0.5);
  }
  70% {
    transform: scale(1.08);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}

.prize-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 10px;
  position: relative;
  width: 100%;
  height: 100%;
  justify-content: center;
}

.prize-emoji {
  font-size: 2.5rem;
}

.prize-name {
  color: #e0e0e0;
  font-size: 0.8rem;
  text-align: center;
  font-weight: 500;
}

.jackpot-badge {
  position: absolute;
  top: 5px;
  right: 5px;
  background: linear-gradient(135deg, #ff4757 0%, #ff6b6b 100%);
  color: #fff;
  padding: 3px 8px;
  border-radius: 10px;
  font-size: 0.6rem;
  font-weight: bold;
  box-shadow: 0 2px 10px rgba(255, 71, 87, 0.5);
}

.hammer-cursor {
  position: absolute;
  top: -20px;
  right: -20px;
  animation: hammerSwing 0.6s ease-in-out;
  z-index: 10;
}

@keyframes hammerSwing {
  0% {
    transform: rotate(0deg) translateY(0);
  }
  30% {
    transform: rotate(-45deg) translateY(-10px);
  }
  60% {
    transform: rotate(45deg) translateY(10px);
  }
  100% {
    transform: rotate(0deg) translateY(0);
  }
}

.hammer-icon {
  font-size: 2rem;
  filter: drop-shadow(0 3px 5px rgba(0, 0, 0, 0.5));
}

.crack-effect {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.crack-particles {
  animation: particlesBurst 0.6s ease-out forwards;
  display: block;
  font-size: 1.5rem;
}

@keyframes particlesBurst {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  50% {
    transform: scale(2);
    opacity: 1;
  }
  100% {
    transform: scale(3);
    opacity: 0;
  }
}

.egg-label {
  color: #ffd700;
  font-size: 0.85rem;
  font-weight: 500;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
}

.egg-prize.highlighted {
  border-color: #ffd700 !important;
  box-shadow: 0 0 40px rgba(255, 215, 0, 0.9),
              inset 0 0 25px rgba(255, 215, 0, 0.3) !important;
  transform: scale(1.05) !important;
  z-index: 10 !important;
  opacity: 1 !important;
  position: relative;
  overflow: visible;
}

.egg-prize.highlighted::before {
  content: '';
  position: absolute;
  top: -8px;
  left: -8px;
  right: -8px;
  bottom: -8px;
  border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
  border: 3px solid #ffd700;
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.8);
  animation: highlightPulse 1s infinite;
  pointer-events: none;
  z-index: 20;
}

@keyframes highlightPulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.8;
    box-shadow: 0 0 30px rgba(255, 215, 0, 0.8),
                0 0 60px rgba(255, 215, 0, 0.4);
  }
  50% {
    transform: scale(1.08);
    opacity: 1;
    box-shadow: 0 0 50px rgba(255, 215, 0, 1),
                0 0 100px rgba(255, 215, 0, 0.6);
  }
}

@keyframes highlightGlow {
  0%, 100% {
    box-shadow: 0 0 40px rgba(255, 215, 0, 0.9),
                inset 0 0 25px rgba(255, 215, 0, 0.3);
  }
  50% {
    box-shadow: 0 0 60px rgba(255, 215, 0, 1),
                inset 0 0 35px rgba(255, 215, 0, 0.5);
  }
}

.start-hint, .spinning-hint {
  text-align: center;
  padding: 15px 30px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 25px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.start-hint p, .spinning-hint p {
  color: #a0a0a0;
  margin: 0;
  font-size: 0.95rem;
}

.hint-small {
  font-size: 0.85rem !important;
  color: #ffd700 !important;
  margin-top: 5px !important;
}

.hammer-animation {
  margin-bottom: 10px;
}

.hammer-spin {
  font-size: 2rem;
  display: inline-block;
  animation: hammerSpin 1s linear infinite;
}

@keyframes hammerSpin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@media (max-width: 480px) {
  .eggs-container {
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    padding: 10px;
  }
  
  .egg-item {
    width: 100px;
  }
  
  .egg-inner {
    width: 80px;
    height: 100px;
  }
  
  .egg-emoji {
    font-size: 3rem;
  }
  
  .prize-emoji {
    font-size: 2rem;
  }
  
  .prize-name, .egg-label {
    font-size: 0.75rem;
  }
}
</style>
