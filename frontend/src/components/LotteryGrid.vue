<template>
  <div class="grid-wrapper">
    <div class="grid-border">
      <div class="decorative-lights">
        <div 
          v-for="i in lightCount" 
          :key="i" 
          class="light"
          :class="{ 'active': activeLights[i] }"
          :style="getLightStyle(i)"
        ></div>
      </div>
      
      <div class="grid-inner">
        <div class="grid-container">
          <div 
            v-for="(cell, index) in gridCells" 
            :key="index" 
            class="grid-cell"
            :class="{ 
              'active': currentActiveIndex === index,
              'highlight': lastWonIndex === index,
              'center-cell': index === 8,
              'jackpot': isJackpotCell(index)
            }"
            @click="handleCellClick(index)"
          >
            <template v-if="index === 8">
              <button 
                class="start-button glow-button"
                :disabled="isSpinning"
                @click.stop="triggerSpin"
              >
                <span v-if="!isSpinning">开始抽奖</span>
                <span v-else>抽奖中</span>
              </button>
            </template>
            <template v-else>
              <div class="cell-content">
                <span class="cell-emoji">{{ getPrizeEmoji(index) }}</span>
                <span class="cell-name">{{ getPrizeName(index) }}</span>
                <span v-if="isJackpotCell(index)" class="jackpot-tag">大奖</span>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

interface Prize {
  id: number
  name: string
  emoji: string
}

interface Props {
  prizes: Prize[]
  isSpinning: boolean
  winningIndex: number
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'spin-start'): void
  (e: 'spin-end'): void
}>()

const lightCount = 20
const activeLights = ref<{ [key: number]: boolean }>({})
const lightInterval = ref<number | null>(null)

const currentActiveIndex = ref(-1)
const lastWonIndex = ref(-1)
const animationInterval = ref<number | null>(null)

const gridCells = computed(() => {
  const cells = []
  for (let i = 0; i < 9; i++) {
    cells.push(i)
  }
  return cells
})

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const getPrizeEmoji = (index: number): string => {
  const prizeIndex = getPrizeIndexByCell(index)
  if (prizeIndex >= 0 && prizeIndex < props.prizes.length) {
    return props.prizes[prizeIndex].emoji
  }
  return '🎁'
}

const getPrizeName = (index: number): string => {
  const prizeIndex = getPrizeIndexByCell(index)
  if (prizeIndex >= 0 && prizeIndex < props.prizes.length) {
    return props.prizes[prizeIndex].name
  }
  return '神秘奖品'
}

const isJackpotCell = (index: number): boolean => {
  const prizeIndex = getPrizeIndexByCell(index)
  if (prizeIndex >= 0 && prizeIndex < props.prizes.length) {
    return JACKPOT_PRIZES.includes(props.prizes[prizeIndex].name)
  }
  return false
}

const getPrizeIndexByCell = (cellIndex: number): number => {
  const cellToPrizeMap = [0, 1, 2, 3, 4, 5, 6, 7, -1]
  return cellToPrizeMap[cellIndex] ?? -1
}

const getCellIndexByPrizeIndex = (prizeIndex: number): number => {
  const prizeToCellMap = [0, 1, 2, 3, 4, 5, 6, 7]
  return prizeToCellMap[prizeIndex] ?? 0
}

const lightPositions = computed(() => {
  const positions: { x: number; y: number }[] = []
  const totalLights = lightCount
  
  for (let i = 0; i < totalLights; i++) {
    const progress = i / totalLights
    const perimeter = 4 * 200
    
    let distance = progress * perimeter
    let x, y
    
    if (distance <= 200) {
      x = distance
      y = 0
    } else if (distance <= 400) {
      x = 200
      y = distance - 200
    } else if (distance <= 600) {
      x = 600 - distance
      y = 200
    } else {
      x = 0
      y = 800 - distance
    }
    
    positions.push({ x, y })
  }
  
  return positions
})

const getLightStyle = (index: number) => {
  const pos = lightPositions.value[index]
  if (!pos) return {}
  
  return {
    left: `${pos.x + 10}px`,
    top: `${pos.y + 10}px`,
    transform: 'translate(-50%, -50%)'
  }
}

const handleCellClick = (index: number) => {
  if (index === 8) return
}

const triggerSpin = () => {
  if (props.isSpinning) return
  emit('spin-start')
}

const startMarqueeAnimation = () => {
  currentActiveIndex.value = -1
  lastWonIndex.value = -1
  
  let speed = 50
  let steps = 0
  const totalSteps = 30 + Math.floor(Math.random() * 10)
  let currentCell = 0
  
  const cellOrder = [0, 1, 2, 3, 4, 5, 6, 7]
  
  const animate = () => {
    currentActiveIndex.value = cellOrder[currentCell % 8]
    currentCell++
    steps++
    
    if (steps < totalSteps) {
      if (steps > totalSteps - 8) {
        speed = 50 + (totalSteps - steps) * 30
      }
      animationInterval.value = window.setTimeout(animate, speed)
    } else {
      const finalCell = getCellIndexByPrizeIndex(props.winningIndex)
      currentActiveIndex.value = finalCell
      lastWonIndex.value = finalCell
      
      setTimeout(() => {
        emit('spin-end')
      }, 500)
    }
  }
  
  animate()
}

const stopMarqueeAnimation = () => {
  if (animationInterval.value) {
    clearTimeout(animationInterval.value)
    animationInterval.value = null
  }
}

const updateLights = () => {
  for (let i = 0; i < lightCount; i++) {
    activeLights.value[i] = Math.random() > 0.5
  }
}

watch(() => props.isSpinning, (newVal) => {
  if (newVal) {
    startMarqueeAnimation()
  } else {
    stopMarqueeAnimation()
  }
})

watch(() => props.winningIndex, (newVal) => {
  if (newVal >= 0) {
    const cellIndex = getCellIndexByPrizeIndex(newVal)
    lastWonIndex.value = cellIndex
  }
})

onMounted(() => {
  updateLights()
  lightInterval.value = window.setInterval(updateLights, 200)
})

onUnmounted(() => {
  if (lightInterval.value) {
    clearInterval(lightInterval.value)
  }
  stopMarqueeAnimation()
})
</script>

<style scoped>
.grid-wrapper {
  position: relative;
  width: 450px;
  height: 450px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.grid-border {
  position: relative;
  width: 420px;
  height: 420px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 50%, #ffd700 100%);
  border-radius: 20px;
  padding: 15px;
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.6),
              0 0 60px rgba(255, 165, 0, 0.4);
}

.decorative-lights {
  position: absolute;
  top: 5px;
  left: 5px;
  right: 5px;
  bottom: 5px;
  pointer-events: none;
  z-index: 10;
}

.light {
  position: absolute;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 0 8px #ffd700, 0 0 15px #ff8c00;
  transition: all 0.2s ease;
  opacity: 0.6;
}

.light.active {
  opacity: 1;
  background: #ffd700;
  box-shadow: 0 0 15px #ffd700, 0 0 25px #ff8c00, 0 0 35px #ff6600;
}

.grid-inner {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-radius: 15px;
  padding: 10px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.grid-container {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(3, 1fr);
  gap: 8px;
  width: 100%;
  height: 100%;
}

.grid-cell {
  background: linear-gradient(135deg, #2a2a4a 0%, #1e1e3e 100%);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  display: flex;
  justify-content: center;
  align-items: center;
  transition: all 0.2s ease;
  position: relative;
}

.grid-cell:hover:not(.center-cell) {
  border-color: rgba(255, 215, 0, 0.3);
}

.grid-cell.active {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.3) 0%, rgba(255, 140, 0, 0.3) 100%);
  border-color: #ffd700;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.6),
              inset 0 0 15px rgba(255, 215, 0, 0.3);
  transform: scale(1.02);
}

.grid-cell.highlight {
  animation: highlightPulse 1s infinite;
  border-color: #ff6b6b;
  box-shadow: 0 0 20px rgba(255, 107, 107, 0.5);
}

@keyframes highlightPulse {
  0%, 100% {
    box-shadow: 0 0 20px rgba(255, 107, 107, 0.5);
  }
  50% {
    box-shadow: 0 0 40px rgba(255, 107, 107, 0.8);
  }
}

.grid-cell.jackpot {
  background: linear-gradient(135deg, rgba(255, 71, 87, 0.2) 0%, rgba(255, 107, 107, 0.1) 100%);
}

.grid-cell.jackpot .cell-name {
  color: #ff6b6b;
}

.grid-cell.center-cell {
  background: linear-gradient(135deg, #1a1a2e 0%, #0f0f1e 100%);
  border: none;
}

.cell-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 5px;
  position: relative;
}

.cell-emoji {
  font-size: 2.5rem;
}

.cell-name {
  font-size: 0.75rem;
  color: #e0e0e0;
  text-align: center;
  font-weight: 500;
}

.jackpot-tag {
  position: absolute;
  top: -5px;
  right: -5px;
  background: linear-gradient(135deg, #ff4757 0%, #ff6b6b 100%);
  color: #fff;
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 0.55rem;
  font-weight: bold;
}

.start-button {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  border: none;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.start-button::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(
    45deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent
  );
  transform: rotate(45deg);
  animation: buttonShine 3s infinite;
}

@keyframes buttonShine {
  0% {
    transform: translateX(-100%) rotate(45deg);
  }
  100% {
    transform: translateX(100%) rotate(45deg);
  }
}

.start-button:not(:disabled):hover {
  transform: scale(1.02);
  box-shadow: 0 0 25px rgba(255, 215, 0, 0.6);
}

.start-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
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
  border-radius: 15px;
  z-index: -1;
  opacity: 0;
  filter: blur(10px);
  transition: opacity 0.3s ease;
}

.glow-button:not(:disabled):hover::after {
  opacity: 0.6;
}

@media (max-width: 768px) {
  .grid-wrapper {
    width: 350px;
    height: 350px;
  }
  
  .grid-border {
    width: 330px;
    height: 330px;
  }
  
  .cell-emoji {
    font-size: 2rem;
  }
  
  .cell-name {
    font-size: 0.65rem;
  }
  
  .start-button {
    font-size: 0.95rem;
  }
  
  .light {
    width: 8px;
    height: 8px;
  }
}
</style>
