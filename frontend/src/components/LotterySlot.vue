<template>
  <div class="slot-machine">
    <div class="slot-container">
      <div class="slot-header">
        <h2 class="slot-title">{{ lotteryType?.name || '老虎机' }}</h2>
        <p class="slot-desc">拉动拉杆，赢取豪华大礼！</p>
      </div>
      
      <div class="slot-machine-body">
        <div class="reels-container">
          <div 
            v-for="reelIndex in 3" 
            :key="reelIndex"
            class="reel-wrapper"
          >
            <div class="reel-window">
              <div 
                class="reel"
                :class="{ 'spinning': isSpinningLocal }"
                :style="getReelTransform(reelIndex)"
              >
                <div 
                  v-for="(item, itemIndex) in getReelItems(reelIndex)" 
                  :key="itemIndex"
                  class="reel-item"
                  :class="{ 
                    'winning': isWinning && isWinningItem(item)
                  }"
                >
                  <span class="item-emoji">{{ item.emoji }}</span>
                  <span class="item-name">{{ item.name }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="lever-wrapper">
          <div 
            class="lever"
            :class="{ 
              'is-pulled': isPulling, 
              'is-spinning': isSpinningLocal 
            }"
            @mousedown="handleLeverDown"
            @mouseup="handleLeverUp"
            @mouseleave="handleLeverUp"
            @touchstart="handleLeverDown"
            @touchend="handleLeverUp"
          >
            <div class="lever-ball"></div>
            <div class="lever-handle"></div>
          </div>
        </div>
      </div>
      
      <div class="slot-footer">
        <div class="lights-container">
          <div 
            v-for="(light, index) in 8" 
            :key="index"
            class="light"
            :class="{ 
              'active': lightActiveStates[index], 
              'winning': isWinning 
            }"
          ></div>
        </div>
        
        <div v-if="isWinning" class="winning-announcement">
          <span class="winning-text">🎊 恭喜中奖！🎊</span>
          <span class="winning-prize">{{ winningPrizeName }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onUnmounted, onMounted } from 'vue'
import { Prize, LotteryType } from '../types'

interface Props {
  prizes: Prize[]
  lotteryType: LotteryType | null
  isSpinning: boolean
  winningIndex: number
}

interface Emits {
  (e: 'spin-start'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const isPulling = ref(false)
const isWinning = ref(false)
const winningPrizeName = ref('')
const isSpinningLocal = ref(false)

const lightActiveStates = ref<boolean[]>(Array(8).fill(false))
let lightInterval: ReturnType<typeof setInterval> | null = null

const reel0Position = ref(0)
const reel1Position = ref(0)
const reel2Position = ref(0)

const itemHeight = 100

const baseItems = computed(() => {
  if (props.prizes.length === 0) {
    return [
      { id: 0, name: '奖品A', emoji: '🎁' },
      { id: 1, name: '奖品B', emoji: '🎁' },
      { id: 2, name: '奖品C', emoji: '🎁' },
      { id: 3, name: '奖品D', emoji: '🎁' },
    ]
  }
  return props.prizes.slice(0, Math.min(8, props.prizes.length))
})

const shuffleArray = <T,>(array: T[]): T[] => {
  const shuffled = [...array]
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]]
  }
  return shuffled
}

const createReelItems = (offset: number) => {
  const items: { id: number; name: string; emoji: string }[] = []
  const base = baseItems.value
  
  const rotatedItems = [...base.slice(offset), ...base.slice(0, offset)]
  
  for (let i = 0; i < 5; i++) {
    rotatedItems.forEach(item => {
      items.push({
        id: item.id,
        name: item.name,
        emoji: item.emoji
      })
    })
  }
  
  return items
}

const reel0Items = ref<{ id: number; name: string; emoji: string }[]>([])
const reel1Items = ref<{ id: number; name: string; emoji: string }[]>([])
const reel2Items = ref<{ id: number; name: string; emoji: string }[]>([])
const reel0StopIndex = ref(0)
const reel1StopIndex = ref(0)
const reel2StopIndex = ref(0)

const initReelItems = () => {
  if (baseItems.value.length < 2) return
  
  const len = baseItems.value.length
  
  const offset0 = Math.floor(Math.random() * len)
  const offset1 = (offset0 + Math.floor(Math.random() * (len - 1)) + 1) % len
  const offset2 = (offset1 + Math.floor(Math.random() * (len - 1)) + 1) % len
  
  reel0Items.value = createReelItems(offset0)
  reel1Items.value = createReelItems(offset1)
  reel2Items.value = createReelItems(offset2)
}

const getReelItems = (reelIndex: number) => {
  if (reelIndex === 1) return reel0Items.value
  if (reelIndex === 2) return reel1Items.value
  return reel2Items.value
}

const totalHeight = computed(() => {
  const items = reel0Items.value.length > 0 ? reel0Items.value : baseItems.value
  return items.length * itemHeight
})

const getReelTransform = (reelIndex: number): string => {
  let position = 0
  
  if (isSpinningLocal.value) {
    if (reelIndex === 1) position = reel0Position.value
    else if (reelIndex === 2) position = reel1Position.value
    else position = reel2Position.value
  } else if (props.winningIndex >= 0 && props.winningIndex < props.prizes.length) {
    const winningPrize = props.prizes[props.winningIndex]
    
    let targetIndex = 0
    if (reelIndex === 1) {
      targetIndex = reel0Items.value.findIndex(item => item.id === winningPrize.id)
    } else if (reelIndex === 2) {
      targetIndex = reel1Items.value.findIndex(item => item.id === winningPrize.id)
    } else {
      targetIndex = reel2Items.value.findIndex(item => item.id === winningPrize.id)
    }
    
    if (targetIndex >= 0) {
      position = targetIndex * itemHeight
    }
  }
  
  return `transform: translateY(-${position}px);`
}

const isWinningItem = (item: { id: number }): boolean => {
  if (props.winningIndex >= 0 && props.winningIndex < props.prizes.length) {
    return item.id === props.prizes[props.winningIndex].id
  }
  return false
}

const startLights = () => {
  let lightIndex = 0
  lightInterval = setInterval(() => {
    lightActiveStates.value = lightActiveStates.value.map((_, i) => 
      i === lightIndex || i === (lightIndex + 4) % 8
    )
    lightIndex = (lightIndex + 1) % 8
  }, 150)
}

const stopLights = () => {
  if (lightInterval) {
    clearInterval(lightInterval)
    lightInterval = null
  }
  if (isWinning.value) {
    lightActiveStates.value = lightActiveStates.value.map(() => true)
  } else {
    lightActiveStates.value = lightActiveStates.value.map(() => false)
  }
}

let animationInterval: ReturnType<typeof setInterval> | null = null

const startAnimation = () => {
  const speed = 30
  
  animationInterval = setInterval(() => {
    reel0Position.value = (reel0Position.value + speed) % totalHeight.value
    reel1Position.value = (reel1Position.value + speed * 0.9) % totalHeight.value
    reel2Position.value = (reel2Position.value + speed * 0.8) % totalHeight.value
  }, 30)
}

const stopAnimation = () => {
  if (animationInterval) {
    clearInterval(animationInterval)
    animationInterval = null
  }
}

const handleLeverDown = () => {
  if (props.isSpinning || isSpinningLocal.value) return
  isPulling.value = true
}

const handleLeverUp = () => {
  if (!isPulling.value || props.isSpinning || isSpinningLocal.value) {
    isPulling.value = false
    return
  }
  
  isPulling.value = false
  emit('spin-start')
}

watch(() => props.isSpinning, (newVal, oldVal) => {
  if (newVal && !oldVal) {
    initReelItems()
    isWinning.value = false
    winningPrizeName.value = ''
    isSpinningLocal.value = true
    startLights()
    startAnimation()
  } else if (!newVal && oldVal) {
    isSpinningLocal.value = false
    stopAnimation()
    stopLights()
    
    if (props.winningIndex >= 0 && props.winningIndex < props.prizes.length) {
      isWinning.value = true
      winningPrizeName.value = props.prizes[props.winningIndex].name
      lightActiveStates.value = lightActiveStates.value.map(() => true)
    }
  }
})

onMounted(() => {
  initReelItems()
})

onUnmounted(() => {
  stopLights()
  stopAnimation()
})
</script>

<style scoped>
.slot-machine {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.slot-container {
  background: linear-gradient(180deg, #2d1b4e 0%, #1a1a2e 50%, #0f0f1a 100%);
  border-radius: 20px;
  padding: 30px;
  border: 4px solid #ffd700;
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.3),
              inset 0 0 50px rgba(0, 0, 0, 0.5);
  position: relative;
}

.slot-header {
  text-align: center;
  margin-bottom: 20px;
}

.slot-title {
  font-size: 2rem;
  color: #ffd700;
  margin: 0 0 10px 0;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.8);
}

.slot-desc {
  color: #a0a0a0;
  font-size: 1rem;
  margin: 0;
}

.slot-machine-body {
  display: flex;
  gap: 20px;
  align-items: stretch;
  justify-content: center;
}

.reels-container {
  display: flex;
  gap: 15px;
  padding: 20px;
  background: linear-gradient(180deg, #0a0a12 0%, #1a1a2e 100%);
  border-radius: 15px;
  border: 3px solid #ffd700;
  box-shadow: inset 0 0 30px rgba(0, 0, 0, 0.8);
}

.reel-wrapper {
  position: relative;
  width: 120px;
  height: 300px;
}

.reel-window {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  border-radius: 10px;
  border: 3px solid #667eea;
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.5);
  background: linear-gradient(180deg, #0a0a12 0%, #1a1a2e 100%);
}

.reel-window::before {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  height: 100px;
  z-index: 10;
  pointer-events: none;
  top: 0;
  background: linear-gradient(180deg, rgba(10, 10, 18, 0.95) 0%, rgba(10, 10, 18, 0) 100%);
}

.reel-window::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  height: 100px;
  z-index: 10;
  pointer-events: none;
  bottom: 0;
  background: linear-gradient(0deg, rgba(10, 10, 18, 0.95) 0%, rgba(10, 10, 18, 0) 100%);
}

.reel {
  transition: transform 0.1s linear;
}

.reel.spinning {
  transition: none;
}

.reel-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100px;
  padding: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.reel-item:last-child {
  border-bottom: none;
}

.item-emoji {
  font-size: 3rem;
  margin-bottom: 5px;
}

.item-name {
  font-size: 0.8rem;
  color: #e0e0e0;
  text-align: center;
}

.reel-item.winning {
  background: rgba(255, 215, 0, 0.2);
  animation: pulse 0.5s ease-in-out infinite alternate;
}

@keyframes pulse {
  from {
    background: rgba(255, 215, 0, 0.1);
  }
  to {
    background: rgba(255, 215, 0, 0.3);
  }
}

.lever-wrapper {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 0 10px;
}

.lever {
  position: relative;
  cursor: pointer;
  width: 50px;
  height: 120px;
  display: flex;
  flex-direction: column;
  align-items: center;
  transition: transform 0.2s ease;
}

.lever.is-pulled,
.lever.is-spinning {
  transform: translateY(40px);
}

.lever-ball {
  width: 40px;
  height: 40px;
  background: radial-gradient(circle at 30% 30%, #ff6b6b, #c92a2a);
  border-radius: 50%;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3),
              inset -3px -3px 10px rgba(0, 0, 0, 0.3);
  position: relative;
  z-index: 2;
}

.lever-ball::before {
  content: '';
  position: absolute;
  top: 8px;
  left: 10px;
  width: 12px;
  height: 8px;
  background: rgba(255, 255, 255, 0.4);
  border-radius: 50%;
}

.lever-handle {
  width: 12px;
  height: 80px;
  background: linear-gradient(90deg, #8b8b8b 0%, #d4d4d4 50%, #8b8b8b 100%);
  border-radius: 6px;
  position: relative;
  z-index: 1;
}

.lever-handle::after {
  content: '';
  position: absolute;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
  width: 30px;
  height: 20px;
  background: linear-gradient(180deg, #555 0%, #333 100%);
  border-radius: 0 0 10px 10px;
}

.lever:hover .lever-ball {
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.5),
              inset -3px -3px 10px rgba(0, 0, 0, 0.3);
}

.slot-footer {
  margin-top: 20px;
}

.lights-container {
  display: flex;
  justify-content: space-between;
  padding: 0 20px;
  margin-bottom: 10px;
}

.light {
  width: 15px;
  height: 15px;
  background: #444;
  border-radius: 50%;
  box-shadow: none;
  transition: all 0.1s ease;
}

.light.active {
  background: #ffd700;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.8);
}

.light.winning {
  background: #ff6b6b;
  box-shadow: 0 0 20px rgba(255, 107, 107, 0.8);
  animation: blink 0.3s ease-in-out infinite alternate;
}

@keyframes blink {
  from {
    opacity: 0.5;
  }
  to {
    opacity: 1;
  }
}

.winning-announcement {
  text-align: center;
  padding: 15px;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  border-radius: 10px;
  border: 2px solid rgba(255, 215, 0, 0.5);
  animation: slideIn 0.5s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.winning-text {
  display: block;
  font-size: 1.2rem;
  color: #ffd700;
  font-weight: bold;
  margin-bottom: 5px;
}

.winning-prize {
  display: block;
  font-size: 1.5rem;
  color: #ff6b6b;
  font-weight: bold;
}

@media (max-width: 768px) {
  .slot-container {
    padding: 20px;
  }
  
  .reels-container {
    gap: 10px;
    padding: 15px;
  }
  
  .reel-wrapper {
    width: 100px;
    height: 250px;
  }
  
  .item-emoji {
    font-size: 2.5rem;
  }
  
  .item-name {
    font-size: 0.7rem;
  }
  
  .slot-title {
    font-size: 1.5rem;
  }
}
</style>
