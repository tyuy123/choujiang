<template>
  <div class="scratch-container">
    <div class="scratch-header">
      <h3 class="scratch-title">🎫 选择一张刮刮卡</h3>
      <p class="scratch-hint">用鼠标或手指涂抹刮开覆盖层</p>
    </div>
    
    <div class="scratch-cards-grid">
      <div 
        v-for="(card, index) in cards" 
        :key="index"
        class="scratch-card-wrapper"
        :class="{ 
          'selected': selectedIndex === index,
          'revealed': isRevealed(index),
          'disabled': isCardDisabled(index),
          'winner': selectedIndex === index && isJackpot
        }"
      >
        <div class="scratch-card">
          <div class="card-background">
            <div class="card-prize">
              <span class="prize-emoji">{{ card.prize?.emoji || '🎁' }}</span>
              <span class="prize-name">{{ card.prize?.name || '未知奖品' }}</span>
            </div>
            <div class="card-decoration">
              <div class="deco-circle" v-for="i in 4" :key="i"></div>
            </div>
          </div>
          
          <div 
            v-if="!isScratchLayerHidden(index)" 
            class="scratch-layer"
            @mousedown="startScratch(index, $event)"
            @touchstart="handleTouchStart(index, $event)"
          >
            <canvas 
              :ref="el => setCanvasRef(index, el)"
              :data-index="index"
              class="scratch-canvas"
            ></canvas>
            <div class="scratch-text">
              <span class="scratch-icon">✦</span>
              <span class="scratch-label">刮开有奖</span>
            </div>
          </div>
          
          <div 
            v-if="isScratchLayerHidden(index)" 
            class="scratch-layer hidden"
          ></div>
          
          <div class="card-shadow"></div>
          
          <div v-if="isRevealed(index) && selectedIndex === index" class="win-animation">
            <div class="sparkle" v-for="i in 8" :key="i" :style="getSparkleStyle(i)"></div>
          </div>
        </div>
        
        <div class="card-number">第 {{ index + 1 }} 张</div>
      </div>
    </div>
    
    <div v-if="isSpinning && !hasScratched" class="scratch-loading">
      <div class="loading-spinner"></div>
      <p>请稍候，正在准备奖品...</p>
    </div>
    
    <div v-if="hasScratched && !showResult" class="scratch-result-bar">
      <button class="continue-button glow-button" @click="emitResult">
        查看结果
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { Prize } from '../types'

interface Card {
  prize: Prize | null
  scratched: boolean
  scratchPercent: number
}

interface Props {
  prizes: Prize[]
  isSpinning: boolean
  winningPrizeId: number
}

const props = withDefaults(defineProps<Props>(), {
  prizes: () => [],
  isSpinning: false,
  winningPrizeId: 0
})

const emit = defineEmits<{
  (e: 'spin-start'): void
  (e: 'spin-complete', prizeId: number): void
}>()

const cards = ref<Card[]>([])
const canvases = ref<(HTMLCanvasElement | null)[]>([])
const isScratching = ref(false)
const currentScratchIndex = ref(-1)
const selectedIndex = ref(-1)
const hasStarted = ref(false)
const hasScratched = ref(false)
const showResult = ref(false)
const revealedIndexes = ref<number[]>([])
const isJackpot = ref(false)

const setCanvasRef = (index: number, el: HTMLCanvasElement | null) => {
  canvases.value[index] = el
}

const isScratchLayerHidden = (index: number) => {
  return cards.value[index]?.scratchPercent >= 50 || revealedIndexes.value.includes(index)
}

const isRevealed = (index: number) => {
  return revealedIndexes.value.includes(index) || (cards.value[index]?.scratchPercent >= 50)
}

const isCardDisabled = (index: number) => {
  return (hasStarted.value && selectedIndex.value !== index) || props.isSpinning
}

const getSparkleStyle = (i: number) => {
  const angle = (i / 8) * Math.PI * 2
  const distance = 60 + Math.random() * 30
  return {
    left: `calc(50% + ${Math.cos(angle) * distance}px)`,
    top: `calc(50% + ${Math.sin(angle) * distance}px)`,
    animationDelay: `${i * 0.1}s`
  }
}

const initCards = () => {
  const cardCount = 6
  const newCards: Card[] = []
  const shuffledPrizes = [...props.prizes].sort(() => Math.random() - 0.5)
  
  const winningPrize = props.prizes.find(p => p.id === props.winningPrizeId)
  const winningCardIndex = Math.floor(Math.random() * cardCount)
  
  for (let i = 0; i < cardCount; i++) {
    let prize: Prize
    if (i === winningCardIndex && winningPrize) {
      prize = winningPrize
    } else {
      const availablePrizes = shuffledPrizes.filter(p => p.id !== props.winningPrizeId)
      prize = availablePrizes[Math.floor(Math.random() * availablePrizes.length)] || props.prizes[0]
    }
    
    newCards.push({
      prize: prize,
      scratched: false,
      scratchPercent: 0
    })
  }
  
  cards.value = newCards
  canvases.value = new Array(cardCount).fill(null)
  selectedIndex.value = -1
  hasStarted.value = false
  hasScratched.value = false
  showResult.value = false
  revealedIndexes.value = []
  isJackpot.value = false
  
  nextTick(() => {
    initCanvases()
  })
}

const initCanvases = () => {
  canvases.value.forEach((canvas, index) => {
    if (!canvas) return
    
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    
    const rect = canvas.getBoundingClientRect()
    const dpr = window.devicePixelRatio || 1
    
    canvas.width = rect.width * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)
    
    drawScratchLayer(ctx, rect.width, rect.height, index)
  })
}

const drawScratchLayer = (ctx: CanvasRenderingContext2D, width: number, height: number, index: number) => {
  const gradient = ctx.createLinearGradient(0, 0, width, height)
  gradient.addColorStop(0, '#9ca3af')
  gradient.addColorStop(0.25, '#d1d5db')
  gradient.addColorStop(0.5, '#9ca3af')
  gradient.addColorStop(0.75, '#d1d5db')
  gradient.addColorStop(1, '#6b7280')
  
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, width, height)
  
  ctx.globalAlpha = 0.3
  for (let i = 0; i < 50; i++) {
    const x = Math.random() * width
    const y = Math.random() * height
    const radius = Math.random() * 3 + 1
    
    ctx.fillStyle = Math.random() > 0.5 ? '#ffffff' : '#4b5563'
    ctx.beginPath()
    ctx.arc(x, y, radius, 0, Math.PI * 2)
    ctx.fill()
  }
  
  ctx.globalAlpha = 1
  
  const lineGradient = ctx.createLinearGradient(0, 0, width, 0)
  lineGradient.addColorStop(0, 'rgba(255,255,255,0)')
  lineGradient.addColorStop(0.5, 'rgba(255,255,255,0.4)')
  lineGradient.addColorStop(1, 'rgba(255,255,255,0)')
  
  ctx.fillStyle = lineGradient
  for (let i = 0; i < 3; i++) {
    const y = (height / 4) * (i + 1)
    ctx.fillRect(0, y - 2, width, 4)
  }
  
  const borderGradient = ctx.createLinearGradient(0, 0, 0, height)
  borderGradient.addColorStop(0, '#ffd700')
  borderGradient.addColorStop(0.5, '#ffed4a')
  borderGradient.addColorStop(1, '#ffd700')
  
  ctx.strokeStyle = borderGradient
  ctx.lineWidth = 3
  ctx.strokeRect(5, 5, width - 10, height - 10)
}

const getEventPosition = (e: MouseEvent | TouchEvent, canvas: HTMLCanvasElement) => {
  const rect = canvas.getBoundingClientRect()
  let clientX: number, clientY: number
  
  if ('touches' in e) {
    clientX = e.touches[0].clientX
    clientY = e.touches[0].clientY
  } else {
    clientX = e.clientX
    clientY = e.clientY
  }
  
  return {
    x: clientX - rect.left,
    y: clientY - rect.top
  }
}

const startScratch = (index: number, e: MouseEvent) => {
  if (hasStarted.value && selectedIndex.value !== index) return
  if (props.isSpinning) return
  
  if (!hasStarted.value) {
    emit('spin-start')
    hasStarted.value = true
  }
  
  isScratching.value = true
  currentScratchIndex.value = index
  selectedIndex.value = index
  
  const canvas = canvases.value[index]
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const pos = getEventPosition(e, canvas)
  scratchAt(ctx, pos.x, pos.y)
  
  cards.value[index].scratched = true
  
  document.addEventListener('mousemove', handleGlobalMouseMove)
  document.addEventListener('mouseup', handleGlobalMouseUp)
  document.addEventListener('touchmove', handleGlobalTouchMove, { passive: false })
  document.addEventListener('touchend', handleGlobalTouchEnd)
}

const handleGlobalMouseMove = (e: MouseEvent) => {
  if (!isScratching.value || currentScratchIndex.value < 0) return
  
  const canvas = canvases.value[currentScratchIndex.value]
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const pos = getEventPosition(e, canvas)
  if (pos.x >= 0 && pos.x <= canvas.offsetWidth && pos.y >= 0 && pos.y <= canvas.offsetHeight) {
    scratchAt(ctx, pos.x, pos.y)
  }
}

const handleGlobalMouseUp = () => {
  endScratch()
}

const handleTouchStart = (index: number, e: TouchEvent) => {
  e.preventDefault()
  const firstTouch = e.touches[0]
  const mouseEvent = {
    clientX: firstTouch.clientX,
    clientY: firstTouch.clientY
  } as MouseEvent
  startScratch(index, mouseEvent)
}

const handleGlobalTouchMove = (e: TouchEvent) => {
  e.preventDefault()
  if (!isScratching.value || currentScratchIndex.value < 0) return
  if (!e.touches || e.touches.length === 0) return
  
  const canvas = canvases.value[currentScratchIndex.value]
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const firstTouch = e.touches[0]
  const mouseEvent = {
    clientX: firstTouch.clientX,
    clientY: firstTouch.clientY
  } as MouseEvent
  
  const pos = getEventPosition(mouseEvent, canvas)
  if (pos.x >= 0 && pos.x <= canvas.offsetWidth && pos.y >= 0 && pos.y <= canvas.offsetHeight) {
    scratchAt(ctx, pos.x, pos.y)
  }
}

const handleGlobalTouchEnd = () => {
  endScratch()
}

const scratchAt = (ctx: CanvasRenderingContext2D, x: number, y: number) => {
  ctx.globalCompositeOperation = 'destination-out'
  
  const gradient = ctx.createRadialGradient(x, y, 0, x, y, 25)
  gradient.addColorStop(0, 'rgba(0, 0, 0, 1)')
  gradient.addColorStop(0.5, 'rgba(0, 0, 0, 0.8)')
  gradient.addColorStop(1, 'rgba(0, 0, 0, 0)')
  
  ctx.fillStyle = gradient
  ctx.beginPath()
  ctx.arc(x, y, 25, 0, Math.PI * 2)
  ctx.fill()
  
  ctx.fillStyle = 'rgba(0, 0, 0, 0.5)'
  ctx.beginPath()
  ctx.arc(x + Math.random() * 10 - 5, y + Math.random() * 10 - 5, 8, 0, Math.PI * 2)
  ctx.fill()
  
  updateScratchPercent()
}

const updateScratchPercent = () => {
  if (currentScratchIndex.value < 0) return
  
  const canvas = canvases.value[currentScratchIndex.value]
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height)
  let transparentPixels = 0
  const totalPixels = imageData.data.length / 4
  
  for (let i = 3; i < imageData.data.length; i += 4) {
    if (imageData.data[i] === 0) {
      transparentPixels++
    }
  }
  
  const percent = (transparentPixels / totalPixels) * 100
  cards.value[currentScratchIndex.value].scratchPercent = percent
  
  if (percent >= 50 && !hasScratched.value) {
    completeScratch()
  }
}

const endScratch = () => {
  document.removeEventListener('mousemove', handleGlobalMouseMove)
  document.removeEventListener('mouseup', handleGlobalMouseUp)
  document.removeEventListener('touchmove', handleGlobalTouchMove)
  document.removeEventListener('touchend', handleGlobalTouchEnd)
  
  if (isScratching.value && cards.value[currentScratchIndex.value]?.scratchPercent >= 50) {
    completeScratch()
  }
  isScratching.value = false
}

const completeScratch = () => {
  if (hasScratched.value) return
  
  hasScratched.value = true
  
  const selectedCard = cards.value[selectedIndex.value]
  if (selectedCard?.prize) {
    selectedCard.scratchPercent = 100
    isJackpot.value = checkIsJackpot(selectedCard.prize.name)
  }
  
  setTimeout(() => {
    revealOtherCards()
  }, 300)
}

const checkIsJackpot = (prizeName: string): boolean => {
  const jackpotPrizes = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]
  return jackpotPrizes.includes(prizeName)
}

const revealOtherCards = () => {
  cards.value.forEach((card, index) => {
    if (index !== selectedIndex.value) {
      revealedIndexes.value.push(index)
    }
  })
}

const emitResult = () => {
  showResult.value = true
  const selectedCard = cards.value[selectedIndex.value]
  if (selectedCard?.prize) {
    emit('spin-complete', selectedCard.prize.id)
  }
}

onMounted(() => {
  if (props.prizes.length > 0) {
    initCards()
  }
})

watch(() => props.prizes, (newPrizes) => {
  if (newPrizes.length > 0 && !hasScratched.value) {
    initCards()
  }
}, { deep: true })

watch(() => props.isSpinning, (newVal) => {
  if (newVal && hasScratched.value) {
    initCards()
  }
})

watch(() => props.winningPrizeId, (newId) => {
  if (newId > 0 && hasScratched.value) {
    const winningPrize = props.prizes.find(p => p.id === newId)
    if (winningPrize && selectedIndex.value >= 0) {
      cards.value[selectedIndex.value].prize = winningPrize
    }
  }
})
</script>

<style scoped>
.scratch-container {
  width: 100%;
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.scratch-header {
  text-align: center;
  margin-bottom: 30px;
}

.scratch-title {
  font-size: 1.5rem;
  color: #ffd700;
  margin: 0 0 10px 0;
  text-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
}

.scratch-hint {
  color: #a0a0a0;
  font-size: 0.95rem;
  margin: 0;
}

.scratch-cards-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 25px;
  margin-bottom: 30px;
}

.scratch-card-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  transition: transform 0.3s ease;
}

.scratch-card-wrapper:not(.disabled):hover {
  transform: translateY(-5px);
}

.scratch-card-wrapper.disabled {
  opacity: 0.7;
}

.scratch-card {
  position: relative;
  width: 180px;
  height: 240px;
  border-radius: 15px;
  overflow: hidden;
  cursor: pointer;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
  transition: all 0.3s ease;
}

.scratch-card-wrapper:not(.disabled) .scratch-card:hover {
  box-shadow: 0 15px 40px rgba(255, 215, 0, 0.3);
}

.scratch-card-wrapper.selected .scratch-card {
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.6), 0 15px 40px rgba(0, 0, 0, 0.4);
}

.scratch-card-wrapper.winner .scratch-card {
  animation: winnerPulse 1s infinite;
}

@keyframes winnerPulse {
  0%, 100% {
    box-shadow: 0 0 30px rgba(255, 215, 0, 0.6), 0 15px 40px rgba(0, 0, 0, 0.4);
  }
  50% {
    box-shadow: 0 0 50px rgba(255, 215, 0, 0.9), 0 15px 40px rgba(0, 0, 0, 0.4);
  }
}

.card-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #1a1a2e 0%, #2d1f3d 50%, #1a1a2e 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border: 3px solid;
  border-image: linear-gradient(135deg, #ffd700, #ff8c00, #ffd700) 1;
}

.card-prize {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  z-index: 2;
}

.prize-emoji {
  font-size: 4rem;
  animation: emojiBounce 2s ease-in-out infinite;
}

@keyframes emojiBounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.prize-name {
  font-size: 1.1rem;
  font-weight: bold;
  color: #fff;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.5);
  text-align: center;
}

.card-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

.deco-circle {
  position: absolute;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.3), rgba(255, 140, 0, 0.3));
  border: 1px solid rgba(255, 215, 0, 0.5);
}

.deco-circle:nth-child(1) { top: 10px; left: 10px; }
.deco-circle:nth-child(2) { top: 10px; right: 10px; }
.deco-circle:nth-child(3) { bottom: 10px; left: 10px; }
.deco-circle:nth-child(4) { bottom: 10px; right: 10px; }

.scratch-layer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  cursor: crosshair;
  transition: opacity 0.5s ease;
  z-index: 10;
}

.scratch-layer.hidden {
  opacity: 0;
  pointer-events: none;
}

.scratch-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  touch-action: none;
}

.scratch-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  pointer-events: none;
}

.scratch-icon {
  font-size: 2rem;
  color: #4a5568;
  animation: iconPulse 1.5s ease-in-out infinite;
}

@keyframes iconPulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.8;
  }
  50% {
    transform: scale(1.1);
    opacity: 1;
  }
}

.scratch-label {
  font-size: 1rem;
  font-weight: bold;
  color: #4a5568;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
  letter-spacing: 2px;
}

.card-shadow {
  position: absolute;
  bottom: 0;
  left: 5%;
  width: 90%;
  height: 10px;
  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.4) 0%, transparent 70%);
  pointer-events: none;
}

.card-number {
  font-size: 0.9rem;
  color: #888;
  margin-top: 5px;
}

.win-animation {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
}

.sparkle {
  position: absolute;
  width: 10px;
  height: 10px;
  background: radial-gradient(circle, #ffd700 0%, transparent 70%);
  border-radius: 50%;
  animation: sparkle 1s ease-in-out infinite;
}

@keyframes sparkle {
  0%, 100% {
    transform: scale(0) rotate(0deg);
    opacity: 0;
  }
  50% {
    transform: scale(1.5) rotate(180deg);
    opacity: 1;
  }
}

.scratch-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  padding: 30px;
  text-align: center;
}

.loading-spinner {
  width: 40px;
  height: 40px;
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

.scratch-loading p {
  color: #a0a0a0;
  margin: 0;
}

.scratch-result-bar {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.continue-button {
  padding: 15px 50px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.continue-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(255, 215, 0, 0.6);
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
  border-radius: 30px;
  z-index: -1;
  opacity: 0;
  filter: blur(10px);
  transition: opacity 0.3s ease;
}

.glow-button:hover::after {
  opacity: 0.6;
}

@media (max-width: 768px) {
  .scratch-cards-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 15px;
  }
  
  .scratch-card {
    width: 150px;
    height: 200px;
  }
  
  .prize-emoji {
    font-size: 3rem;
  }
  
  .prize-name {
    font-size: 0.95rem;
  }
}

@media (max-width: 480px) {
  .scratch-container {
    padding: 10px;
  }
  
  .scratch-cards-grid {
    grid-template-columns: 1fr;
    gap: 20px;
    justify-items: center;
  }
  
  .scratch-card {
    width: 200px;
    height: 270px;
  }
}
</style>
