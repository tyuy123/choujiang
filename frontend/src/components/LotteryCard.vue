<template>
  <div class="card-wrapper">
    <div class="game-header">
      <p class="instruction">
        选择一张卡片翻开，赢取奖品！
      </p>
    </div>
    
    <div class="cards-container">
      <div 
        v-for="(card, index) in cardPositions" 
        :key="index"
        class="card-item"
        :class="{
          'selected': selectedCardIndex === index,
          'flipped': flippedCards.includes(index),
          'highlight': highlightCardIndex === index && flippedCards.includes(index),
          'disabled': isSpinning
        }"
        @click="handleCardClick(index)"
      >
        <div class="card-inner">
          <div class="card-back">
            <span class="card-cover">❓</span>
            <span class="card-label">点击翻牌</span>
          </div>
          <div class="card-front" :class="{ 'jackpot': isJackpotPrize(getCardPrize(index)) }">
            <span class="card-emoji">{{ getCardEmoji(index) }}</span>
            <span class="card-name">{{ getCardName(index) }}</span>
            <span v-if="isJackpotPrize(getCardPrize(index))" class="card-jackpot-badge">大奖</span>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="!isSpinning && selectedCardIndex === -1" class="start-hint">
      <p>选择上方任意卡片开始抽奖</p>
    </div>
    
    <div v-else-if="isSpinning" class="spinning-hint">
      <div class="loading-dots">
        <span></span><span></span><span></span>
      </div>
      <p>正在揭晓...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'

interface Prize {
  id: number
  name: string
  emoji: string
}

interface CardPosition {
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

const cardCount = 6

const selectedCardIndex = ref(-1)
const flippedCards = ref<number[]>([])
const highlightCardIndex = ref(-1)
const cardPositions = ref<CardPosition[]>([])

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const shuffleCards = () => {
  const positions: CardPosition[] = []
  for (let i = 0; i < cardCount; i++) {
    positions.push({
      prizeIndex: i % props.prizes.length
    })
  }
  
  for (let i = positions.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [positions[i], positions[j]] = [positions[j], positions[i]]
  }
  
  cardPositions.value = positions
}

const resetCards = () => {
  selectedCardIndex.value = -1
  flippedCards.value = []
  highlightCardIndex.value = -1
  shuffleCards()
  emit('reset')
}

const getCardPrize = (index: number): Prize | null => {
  if (index < 0 || index >= cardPositions.value.length) return null
  const prizeIdx = cardPositions.value[index]?.prizeIndex
  if (prizeIdx === undefined || prizeIdx < 0 || prizeIdx >= props.prizes.length) return null
  return props.prizes[prizeIdx] || null
}

const getCardEmoji = (index: number): string => {
  const prize = getCardPrize(index)
  return prize?.emoji || '🎁'
}

const getCardName = (index: number): string => {
  const prize = getCardPrize(index)
  return prize?.name || '神秘奖品'
}

const isJackpotPrize = (prize: Prize | null): boolean => {
  if (!prize) return false
  return JACKPOT_PRIZES.includes(prize.name)
}

const handleCardClick = (index: number) => {
  if (props.isSpinning) return
  if (flippedCards.value.includes(index)) return
  if (selectedCardIndex.value !== -1) return
  
  selectedCardIndex.value = index
  emit('spin-start')
}

const triggerFlipAnimation = () => {
  if (selectedCardIndex.value === -1) return
  
  const winningPrize = props.prizes.find(p => p.id === props.winningPrizeId)
  
  if (winningPrize) {
    const winningPrizeIndex = props.prizes.indexOf(winningPrize)
    const currentSelectedPrizeIdx = cardPositions.value[selectedCardIndex.value]?.prizeIndex
    
    if (currentSelectedPrizeIdx !== winningPrizeIndex) {
      let swapIndex = -1
      for (let i = 0; i < cardPositions.value.length; i++) {
        if (cardPositions.value[i].prizeIndex === winningPrizeIndex) {
          swapIndex = i
          break
        }
      }
      
      if (swapIndex >= 0 && swapIndex !== selectedCardIndex.value) {
        const temp = cardPositions.value[selectedCardIndex.value].prizeIndex
        cardPositions.value[selectedCardIndex.value].prizeIndex = winningPrizeIndex
        cardPositions.value[swapIndex].prizeIndex = temp
      }
    }
  }
  
  highlightCardIndex.value = selectedCardIndex.value
  
  const allIndices = Array.from({ length: cardCount }, (_, i) => i)
  
  let delay = 0
  allIndices.forEach((idx) => {
    setTimeout(() => {
      if (!flippedCards.value.includes(idx)) {
        flippedCards.value.push(idx)
      }
      
      if (idx === allIndices[allIndices.length - 1]) {
        setTimeout(() => {
          emit('spin-end')
        }, 500)
      }
    }, delay)
    delay += 200
  })
}

onMounted(() => {
  shuffleCards()
})

watch(() => props.isSpinning, (newVal) => {
  if (newVal) {
    triggerFlipAnimation()
  }
})

watch(() => props.winningIndex, (newVal) => {
  if (newVal >= 0) {
    highlightCardIndex.value = selectedCardIndex.value
  }
})

defineExpose({
  resetCards
})
</script>

<style scoped>
.card-wrapper {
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

.cards-container {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  padding: 20px;
}

.card-item {
  width: 120px;
  height: 160px;
  perspective: 1000px;
  cursor: pointer;
}

.card-item.disabled {
  cursor: not-allowed;
}

.card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  transform-style: preserve-3d;
  transition: transform 0.6s ease;
}

.card-item.flipped .card-inner {
  transform: rotateY(180deg);
}

.card-back, .card-front {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 15px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border: 3px solid;
}

.card-back {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: rgba(255, 255, 255, 0.3);
  box-shadow: 0 5px 20px rgba(102, 126, 234, 0.5);
}

.card-front {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-color: rgba(255, 215, 0, 0.5);
  transform: rotateY(180deg);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.3);
  padding: 10px;
  position: relative;
}

.card-front.jackpot {
  background: linear-gradient(135deg, #2a1a2e 0%, #1e162e 100%);
  border-color: rgba(255, 71, 87, 0.6);
}

.card-item:hover:not(.disabled) .card-back {
  box-shadow: 0 8px 30px rgba(102, 126, 234, 0.7),
              0 0 20px rgba(255, 215, 0, 0.3);
  transform: translateY(-5px);
  transition: all 0.3s ease;
}

.card-item:hover:not(.disabled) .card-inner {
  transform: translateY(-5px);
}

.card-cover {
  font-size: 3.5rem;
  margin-bottom: 10px;
}

.card-label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 0.85rem;
  font-weight: 500;
}

.card-emoji {
  font-size: 3rem;
  margin-bottom: 8px;
}

.card-name {
  color: #e0e0e0;
  font-size: 0.85rem;
  text-align: center;
  font-weight: 500;
}

.card-jackpot-badge {
  position: absolute;
  top: -8px;
  right: -8px;
  background: linear-gradient(135deg, #ff4757 0%, #ff6b6b 100%);
  color: #fff;
  padding: 3px 8px;
  border-radius: 10px;
  font-size: 0.65rem;
  font-weight: bold;
  box-shadow: 0 2px 10px rgba(255, 71, 87, 0.5);
}

.card-item.highlight .card-front {
  animation: highlightGlow 1s infinite;
  border-color: #ffd700;
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.8),
              inset 0 0 20px rgba(255, 215, 0, 0.2);
}

@keyframes highlightGlow {
  0%, 100% {
    box-shadow: 0 0 30px rgba(255, 215, 0, 0.8),
                inset 0 0 20px rgba(255, 215, 0, 0.2);
  }
  50% {
    box-shadow: 0 0 50px rgba(255, 215, 0, 1),
                inset 0 0 30px rgba(255, 215, 0, 0.4);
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

.loading-dots {
  display: flex;
  justify-content: center;
  gap: 5px;
  margin-bottom: 10px;
}

.loading-dots span {
  width: 8px;
  height: 8px;
  background: #ffd700;
  border-radius: 50%;
  animation: dotBounce 1.4s infinite ease-in-out;
}

.loading-dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-dots span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes dotBounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

@media (max-width: 480px) {
  .cards-container {
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    padding: 10px;
  }
  
  .card-item {
    width: 100px;
    height: 135px;
  }
  
  .card-cover {
    font-size: 2.8rem;
  }
  
  .card-emoji {
    font-size: 2.5rem;
  }
  
  .card-name, .card-label {
    font-size: 0.75rem;
  }
}
</style>
