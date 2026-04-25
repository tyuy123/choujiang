<template>
  <div class="wheel-wrapper">
    <div class="pointer-outer">
      <svg class="pointer-svg" viewBox="0 0 60 80" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="pointerGradientOuter" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" style="stop-color:#ffd700;stop-opacity:1" />
            <stop offset="100%" style="stop-color:#ff8c00;stop-opacity:1" />
          </linearGradient>
          <filter id="pointerGlowOuter">
            <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>
        <path 
          d="M30 80 L60 55 Q60 30 50 15 L30 0 L10 15 Q0 30 0 55 Z" 
          fill="url(#pointerGradientOuter)" 
          stroke="#fff" 
          stroke-width="2"
          filter="url(#pointerGlowOuter)"
        />
        <circle cx="30" cy="45" r="12" fill="#fff" opacity="0.3"/>
      </svg>
    </div>
    
    <div class="wheel-border">
      <div class="decorative-lights">
        <div 
          v-for="i in lightCount" 
          :key="i" 
          class="light"
          :class="{ 'active': activeLights[i] }"
          :style="getLightStyle(i)"
        ></div>
      </div>
      
      <div class="wheel-inner">
        <div 
          class="wheel"
          :style="{ transform: `rotate(${rotation}deg)` }"
          :class="{ 'spinning': isSpinning }"
        >
          <svg 
            class="wheel-svg" 
            viewBox="0 0 400 400" 
            xmlns="http://www.w3.org/2000/svg"
          >
            <defs>
              <radialGradient id="wheelGradient" cx="50%" cy="50%" r="50%">
                <stop offset="0%" style="stop-color:#2a2a4a;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#1a1a3a;stop-opacity:1" />
              </radialGradient>
              
              <linearGradient id="goldGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#ffd700;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#ffed4a;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#ffd700;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="redGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#ff6b6b;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#ee5a5a;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="blueGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#4ecdc4;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#44a3a0;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="purpleGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#a855f7;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#9333ea;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="greenGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#22c55e;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#16a34a;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="orangeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#f97316;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#ea580c;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="pinkGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#ec4899;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#db2777;stop-opacity:1" />
              </linearGradient>
              
              <linearGradient id="cyanGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#06b6d4;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#0891b2;stop-opacity:1" />
              </linearGradient>
              
              <filter id="glow">
                <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
                <feMerge>
                  <feMergeNode in="coloredBlur"/>
                  <feMergeNode in="SourceGraphic"/>
                </feMerge>
              </filter>
            </defs>
            
            <circle cx="200" cy="200" r="195" fill="url(#wheelGradient)" stroke="url(#goldGradient)" stroke-width="5"/>
            
            <g v-for="(prize, index) in prizes" :key="index">
              <path
                :d="getSegmentPath(index)"
                :fill="getSegmentColor(index)"
                stroke="#ffffff"
                stroke-width="1"
              />
              
              <g :transform="getTextTransform(index)">
                <text
                  class="prize-text"
                  :transform="`rotate(${segmentAngle / 2})`"
                  text-anchor="middle"
                  fill="#ffffff"
                  font-size="14"
                  font-weight="bold"
                >
                  <tspan x="0" dy="-5">{{ prize.emoji }}</tspan>
                  <tspan x="0" dy="18" font-size="10">{{ prize.name }}</tspan>
                </text>
              </g>
            </g>
            
            <circle cx="200" cy="200" r="45" fill="url(#goldGradient)" filter="url(#glow)"/>
            <circle cx="200" cy="200" r="38" fill="url(#redGradient)"/>
            <circle cx="200" cy="200" r="30" fill="#1a1a3a"/>
            
            <text 
              x="200" 
              y="200" 
              text-anchor="middle" 
              dominant-baseline="middle"
              fill="#ffd700"
              font-size="12"
              font-weight="bold"
            >
              抽奖
            </text>
          </svg>
        </div>
      </div>
    </div>
    
    <div class="spin-trigger">
      <button 
        class="center-button glow-button"
        :disabled="isSpinning"
        @click="triggerSpin"
      >
        <span v-if="!isSpinning">GO</span>
        <span v-else>🎲</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

interface Prize {
  name: string
  emoji: string
}

interface Props {
  prizes: Prize[]
  isSpinning: boolean
  rotation: number
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'spin-start'): void
  (e: 'spin-end'): void
}>()

const lightCount = 24
const activeLights = ref<{ [key: number]: boolean }>({})
const lightInterval = ref<number | null>(null)

const segmentAngle = computed(() => 360 / props.prizes.length)
const centerX = 200
const centerY = 200
const radius = 180
const innerRadius = 50

const getSegmentPath = (index: number) => {
  const startAngle = (index * segmentAngle.value - 90) * Math.PI / 180
  const endAngle = ((index + 1) * segmentAngle.value - 90) * Math.PI / 180
  
  const x1 = centerX + innerRadius * Math.cos(startAngle)
  const y1 = centerY + innerRadius * Math.sin(startAngle)
  const x2 = centerX + radius * Math.cos(startAngle)
  const y2 = centerY + radius * Math.sin(startAngle)
  const x3 = centerX + radius * Math.cos(endAngle)
  const y3 = centerY + radius * Math.sin(endAngle)
  const x4 = centerX + innerRadius * Math.cos(endAngle)
  const y4 = centerY + innerRadius * Math.sin(endAngle)
  
  const largeArcFlag = segmentAngle.value > 180 ? 1 : 0
  
  return `M ${x1} ${y1} L ${x2} ${y2} A ${radius} ${radius} 0 ${largeArcFlag} 1 ${x3} ${y3} L ${x4} ${y4} A ${innerRadius} ${innerRadius} 0 ${largeArcFlag} 0 ${x1} ${y1} Z`
}

const segmentColors = [
  'url(#redGradient)',
  'url(#goldGradient)',
  'url(#blueGradient)',
  'url(#purpleGradient)',
  'url(#greenGradient)',
  'url(#orangeGradient)',
  'url(#pinkGradient)',
  'url(#cyanGradient)',
  'url(#redGradient)',
  'url(#goldGradient)'
]

const getSegmentColor = (index: number) => {
  return segmentColors[index % segmentColors.length]
}

const getTextTransform = (index: number) => {
  const angle = index * segmentAngle.value + segmentAngle.value / 2
  const textRadius = (innerRadius + radius) / 2
  const x = centerX + textRadius * Math.cos((angle - 90) * Math.PI / 180)
  const y = centerY + textRadius * Math.sin((angle - 90) * Math.PI / 180)
  return `translate(${x}, ${y}) rotate(${angle})`
}

const getLightStyle = (index: number) => {
  const angle = (index / lightCount) * 360
  const lightRadius = 205
  const x = 200 + lightRadius * Math.cos((angle - 90) * Math.PI / 180)
  const y = 200 + lightRadius * Math.sin((angle - 90) * Math.PI / 180)
  return {
    left: `${x}px`,
    top: `${y}px`,
    transform: 'translate(-50%, -50%)'
  }
}

const triggerSpin = () => {
  if (props.isSpinning) return
  emit('spin-start')
}

const updateLights = () => {
  for (let i = 0; i < lightCount; i++) {
    activeLights.value[i] = Math.random() > 0.5
  }
}

onMounted(() => {
  updateLights()
  lightInterval.value = window.setInterval(updateLights, 200)
})

onUnmounted(() => {
  if (lightInterval.value) {
    clearInterval(lightInterval.value)
  }
})
</script>

<style scoped>
.wheel-wrapper {
  position: relative;
  width: 450px;
  height: 480px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  align-items: center;
  padding-top: 30px;
}

.pointer-outer {
  position: relative;
  width: 50px;
  height: 60px;
  z-index: 1000;
  margin-bottom: -10px;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.5));
  animation: pointerPulse 1.5s ease-in-out infinite;
}

@keyframes pointerPulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

.pointer-svg {
  width: 100%;
  height: 100%;
}

.wheel-border {
  position: relative;
  width: 420px;
  height: 420px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 50%, #ffd700 100%);
  padding: 10px;
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.6),
              0 0 60px rgba(255, 165, 0, 0.4),
              inset 0 0 20px rgba(255, 255, 255, 0.3);
}

.decorative-lights {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
}

.light {
  position: absolute;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 0 10px #ffd700, 0 0 20px #ff8c00;
  transition: all 0.2s ease;
  opacity: 0.7;
}

.light.active {
  opacity: 1;
  background: #ffd700;
  box-shadow: 0 0 15px #ffd700, 0 0 30px #ff8c00, 0 0 45px #ff6600;
}

.wheel-inner {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  overflow: hidden;
}

.wheel {
  width: 100%;
  height: 100%;
  transition: transform 4s cubic-bezier(0.17, 0.67, 0.12, 0.99);
}

.wheel.spinning {
  transition: transform 4s cubic-bezier(0.17, 0.67, 0.12, 0.99);
}

.wheel-svg {
  width: 100%;
  height: 100%;
}

.prize-text {
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.8);
}

.spin-trigger {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 50;
  pointer-events: none;
}

.center-button {
  width: 70px;
  height: 70px;
  border-radius: 50%;
  border: none;
  font-size: 1.3rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  pointer-events: auto;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.center-button:disabled {
  opacity: 0.8;
  cursor: default;
}

.center-button:not(:disabled):hover {
  transform: scale(1.05);
}

@media (max-width: 768px) {
  .wheel-wrapper {
    width: 350px;
    height: 380px;
    padding-top: 20px;
  }
  
  .pointer-outer {
    width: 40px;
    height: 50px;
  }
  
  .wheel-border {
    width: 330px;
    height: 330px;
  }
  
  .center-button {
    width: 55px;
    height: 55px;
    font-size: 1.1rem;
  }
  
  .light {
    width: 10px;
    height: 10px;
  }
}
</style>