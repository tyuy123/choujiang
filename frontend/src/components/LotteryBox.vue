<template>
  <div class="box-wrapper">
    <div class="game-header">
      <p class="instruction">
        点击抽奖箱，摇晃并抽取幸运奖品！
      </p>
    </div>
    
    <div class="game-container" :class="{ 'shaking': isShaking, 'idle': !isShaking && !hasSpun }">
      <div class="lottery-box" @click="handleBoxClick" :class="{ 'shaking': isShaking, 'disabled': isSpinning }">
        <div class="box-body">
          <div class="box-front">
            <div class="box-decoration">
              <div class="deco-circle"></div>
              <div class="deco-circle"></div>
              <div class="deco-circle"></div>
            </div>
            <div class="box-label">
              <span class="label-icon">🎁</span>
              <span class="label-text">抽奖箱</span>
            </div>
            <div class="box-slots">
              <div v-for="i in 5" :key="i" class="slot-hole"></div>
            </div>
          </div>
          
          <div class="box-inside" v-if="isShaking">
            <div v-for="ball in shakingBalls" :key="ball.id" class="floating-ball" :style="ball.style">
              <span class="ball-emoji">{{ ball.emoji }}</span>
            </div>
          </div>
        </div>
        
        <div class="box-top">
          <div class="top-handle"></div>
        </div>
        
        <div class="box-shadow"></div>
      </div>
      
      <Transition name="ball-fly">
        <div v-if="showFlyingBall" class="flying-ball-container" :style="ballPosition">
          <div class="flying-prize-ball" :class="{ 'exploding': isBallExploding }">
            <div class="ball-inner">
              <span class="ball-emoji">{{ flyingBallEmoji }}</span>
            </div>
            <div class="ball-glow"></div>
          </div>
          
          <Transition name="prize-reveal">
            <div v-if="showPrizeReveal" class="prize-reveal-card">
              <div class="prize-card-inner">
                <div class="prize-badge" :class="{ 'jackpot': isJackpotPrize }">
                  <span v-if="isJackpotPrize">🎉 大奖</span>
                  <span v-else>🎁 奖品</span>
                </div>
                <div class="prize-emoji-large">{{ flyingBallEmoji }}</div>
                <div class="prize-name-large">{{ winningPrize?.name || '神秘奖品' }}</div>
                <div v-if="isJackpotPrize" class="jackpot-fireworks">
                  <div v-for="i in 8" :key="i" class="firework" :style="getFireworkStyle(i)"></div>
                </div>
              </div>
            </div>
          </Transition>
        </div>
      </Transition>
      
      <div v-if="!isSpinning && !showFlyingBall" class="start-hint">
        <p>点击上方抽奖箱开始抽奖</p>
      </div>
      
      <div v-else-if="isShaking" class="shaking-hint">
        <div class="shake-animation">
          <span>🎲</span>
        </div>
        <p>正在摇晃抽奖箱...</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed, reactive } from 'vue'

interface Prize {
  id: number
  name: string
  emoji: string
}

interface Ball {
  id: number
  emoji: string
  style: Record<string, string>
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

const isShaking = ref(false)
const hasSpun = ref(false)
const showFlyingBall = ref(false)
const isBallExploding = ref(false)
const showPrizeReveal = ref(false)
const flyingBallEmoji = ref('🎁')
const winningPrize = ref<Prize | null>(null)
const isJackpotPrize = ref(false)
const shakingBalls = ref<Ball[]>([])

const ballPosition = reactive({
  top: '50%',
  left: '50%',
  transform: 'translate(-50%, -50%)'
})

const JACKPOT_PRIZES = ["苹果手机", "华为手机", "苹果笔记本电脑", "1000元现金"]

const generateShakingBalls = () => {
  const balls: Ball[] = []
  const ballEmojis = props.prizes.map(p => p.emoji)
  
  for (let i = 0; i < 10; i++) {
    const emoji = ballEmojis[i % ballEmojis.length]
    balls.push({
      id: i,
      emoji: emoji,
      style: {
        animationDelay: `${Math.random() * 0.5}s`,
        '--ball-x': `${Math.random() * 60 - 30}px`,
        '--ball-y': `${Math.random() * 60 - 30}px`
      }
    })
  }
  shakingBalls.value = balls
}

const handleBoxClick = () => {
  if (props.isSpinning || isShaking.value || showFlyingBall.value) return
  
  emit('spin-start')
}

const startShakingAnimation = () => {
  isShaking.value = true
  hasSpun.value = true
  generateShakingBalls()
  
  setTimeout(() => {
    isShaking.value = false
    launchFlyingBall()
  }, 2000)
}

const launchFlyingBall = () => {
  const prize = props.prizes.find(p => p.id === props.winningPrizeId)
  if (prize) {
    winningPrize.value = prize
    flyingBallEmoji.value = prize.emoji
    isJackpotPrize.value = JACKPOT_PRIZES.includes(prize.name)
  }
  
  showFlyingBall.value = true
  
  ballPosition.top = '30%'
  ballPosition.left = '50%'
  ballPosition.transform = 'translate(-50%, -50%) scale(1.5)'
  
  setTimeout(() => {
    isBallExploding.value = true
    
    setTimeout(() => {
      showPrizeReveal.value = true
      
      setTimeout(() => {
        emit('spin-end')
      }, 2000)
    }, 600)
  }, 800)
}

const getFireworkStyle = (index: number) => {
  const angle = (index / 8) * Math.PI * 2
  const distance = 80 + Math.random() * 40
  return {
    '--fw-x': `${Math.cos(angle) * distance}px`,
    '--fw-y': `${Math.sin(angle) * distance}px`,
    animationDelay: `${index * 0.1}s`
  }
}

const resetGame = () => {
  isShaking.value = false
  hasSpun.value = false
  showFlyingBall.value = false
  isBallExploding.value = false
  showPrizeReveal.value = false
  winningPrize.value = null
  isJackpotPrize.value = false
  shakingBalls.value = []
  ballPosition.top = '50%'
  ballPosition.left = '50%'
  ballPosition.transform = 'translate(-50%, -50%)'
  emit('reset')
}

onMounted(() => {
})

watch(() => props.isSpinning, (newVal) => {
  if (newVal) {
    startShakingAnimation()
  }
})

defineExpose({
  resetGame
})
</script>

<style scoped>
.box-wrapper {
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

.game-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
  position: relative;
  min-height: 400px;
  width: 100%;
  justify-content: center;
}

.lottery-box {
  position: relative;
  cursor: pointer;
  transition: all 0.3s ease;
  transform-style: preserve-3d;
}

.lottery-box:hover:not(.disabled) {
  transform: scale(1.05) translateY(-5px);
}

.lottery-box.disabled {
  cursor: not-allowed;
}

.lottery-box.shaking {
  animation: boxShake 0.5s ease-in-out infinite;
}

@keyframes boxShake {
  0%, 100% { transform: translateX(0) rotate(0deg); }
  10% { transform: translateX(-15px) rotate(-5deg); }
  20% { transform: translateX(15px) rotate(5deg); }
  30% { transform: translateX(-10px) rotate(-3deg); }
  40% { transform: translateX(10px) rotate(3deg); }
  50% { transform: translateX(-5px) rotate(-2deg); }
  60% { transform: translateX(5px) rotate(2deg); }
}

.box-body {
  width: 200px;
  height: 180px;
  position: relative;
  perspective: 1000px;
  overflow: hidden;
}

.box-front {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #8B4513 0%, #A0522D 25%, #CD853F 50%, #A0522D 75%, #8B4513 100%);
  border: 6px solid #5D3A1A;
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  padding: 15px;
  box-sizing: border-box;
  position: relative;
  z-index: 2;
  box-shadow: 
    inset 0 0 30px rgba(0, 0, 0, 0.3),
    0 5px 20px rgba(0, 0, 0, 0.4);
}

.box-front::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    linear-gradient(90deg, transparent 48%, rgba(255, 215, 0, 0.3) 49%, rgba(255, 215, 0, 0.3) 51%, transparent 52%),
    linear-gradient(0deg, transparent 48%, rgba(255, 215, 0, 0.3) 49%, rgba(255, 215, 0, 0.3) 51%, transparent 52%);
  background-size: 20px 20px;
  pointer-events: none;
  opacity: 0.5;
}

.box-decoration {
  display: flex;
  gap: 20px;
}

.deco-circle {
  width: 30px;
  height: 30px;
  background: radial-gradient(circle at 30% 30%, #ffd700, #b8860b);
  border-radius: 50%;
  box-shadow: 
    0 2px 5px rgba(0, 0, 0, 0.4),
    inset 0 2px 4px rgba(255, 255, 255, 0.4);
}

.box-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.label-icon {
  font-size: 2.5rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.5));
}

.label-text {
  color: #ffd700;
  font-size: 1.2rem;
  font-weight: bold;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  letter-spacing: 2px;
}

.box-slots {
  display: flex;
  gap: 10px;
}

.slot-hole {
  width: 30px;
  height: 12px;
  background: linear-gradient(180deg, #3D2314 0%, #1A0F0A 100%);
  border-radius: 6px;
  box-shadow: 
    inset 0 2px 4px rgba(0, 0, 0, 0.8),
    0 -1px 0 rgba(255, 255, 255, 0.1);
}

.box-inside {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  z-index: 1;
}

.floating-ball {
  position: absolute;
  width: 35px;
  height: 35px;
  background: radial-gradient(circle at 30% 30%, #fff, #e0e0e0);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  animation: ballFloat 0.4s ease-in-out infinite alternate;
}

.floating-ball:nth-child(1) { top: 20px; left: 20px; }
.floating-ball:nth-child(2) { top: 60px; right: 25px; }
.floating-ball:nth-child(3) { bottom: 30px; left: 35px; }
.floating-ball:nth-child(4) { bottom: 20px; right: 15px; }
.floating-ball:nth-child(5) { top: 40px; left: 80px; }
.floating-ball:nth-child(6) { top: 70px; left: 60px; }
.floating-ball:nth-child(7) { bottom: 50px; right: 60px; }
.floating-ball:nth-child(8) { top: 30px; right: 50px; }
.floating-ball:nth-child(9) { bottom: 40px; left: 50px; }
.floating-ball:nth-child(10) { bottom: 25px; left: 90px; }

@keyframes ballFloat {
  0% { transform: translateY(0) translateX(0); }
  100% { transform: translateY(-15px) translateX(10px); }
}

.ball-emoji {
  font-size: 1.2rem;
}

.box-top {
  position: absolute;
  top: -35px;
  left: -5px;
  width: 210px;
  height: 40px;
  background: linear-gradient(180deg, #A0522D 0%, #8B4513 100%);
  border: 5px solid #5D3A1A;
  border-radius: 10px 10px 0 0;
  z-index: 3;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.3);
}

.top-handle {
  position: absolute;
  top: -25px;
  left: 50%;
  transform: translateX(-50%);
  width: 80px;
  height: 25px;
  border: 6px solid #5D3A1A;
  border-bottom: none;
  border-radius: 20px 20px 0 0;
  background: linear-gradient(180deg, #CD853F 0%, #A0522D 100%);
}

.box-shadow {
  position: absolute;
  bottom: -15px;
  left: 50%;
  transform: translateX(-50%);
  width: 180px;
  height: 20px;
  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.4) 0%, transparent 70%);
  z-index: 0;
}

.flying-ball-container {
  position: absolute;
  transition: all 0.8s cubic-bezier(0.68, -0.55, 0.265, 1.55);
  z-index: 100;
}

.flying-prize-ball {
  width: 100px;
  height: 100px;
  background: radial-gradient(circle at 30% 30%, #fff, #f0f0f0, #d0d0d0);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 
    0 5px 30px rgba(255, 215, 0, 0.6),
    0 0 60px rgba(255, 215, 0, 0.3),
    inset 0 5px 15px rgba(255, 255, 255, 0.8);
  position: relative;
}

.flying-prize-ball.exploding {
  animation: ballExplode 0.6s ease-out forwards;
}

@keyframes ballExplode {
  0% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.3); opacity: 0.8; }
  100% { transform: scale(0.5); opacity: 0; }
}

.ball-inner {
  display: flex;
  align-items: center;
  justify-content: center;
}

.ball-inner .ball-emoji {
  font-size: 3rem;
}

.ball-glow {
  position: absolute;
  top: -20px;
  left: -20px;
  right: -20px;
  bottom: -20px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 215, 0, 0.5) 0%, transparent 70%);
  animation: glowPulse 1s ease-in-out infinite;
  pointer-events: none;
}

@keyframes glowPulse {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.2); opacity: 1; }
}

.prize-reveal-card {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  min-width: 250px;
  background: linear-gradient(135deg, #1a1a2e 0%, #2d1f3d 100%);
  border: 3px solid #ffd700;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 
    0 10px 50px rgba(255, 215, 0, 0.5),
    0 0 100px rgba(255, 215, 0, 0.2);
  z-index: 200;
}

.prize-card-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  position: relative;
}

.prize-badge {
  padding: 8px 20px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 0.95rem;
  background: linear-gradient(135deg, #4a5568 0%, #2d3748 100%);
  color: #fff;
}

.prize-badge.jackpot {
  background: linear-gradient(135deg, #ff4757 0%, #ff6b6b 100%);
  animation: badgePulse 1s ease-in-out infinite;
}

@keyframes badgePulse {
  0%, 100% { box-shadow: 0 0 15px rgba(255, 71, 87, 0.6); }
  50% { box-shadow: 0 0 30px rgba(255, 71, 87, 1); }
}

.prize-emoji-large {
  font-size: 5rem;
  animation: emojiBounce 2s ease-in-out infinite;
}

@keyframes emojiBounce {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-10px) scale(1.1); }
}

.prize-name-large {
  font-size: 1.4rem;
  font-weight: bold;
  color: #ffd700;
  text-align: center;
  text-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
}

.jackpot-fireworks {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 100%;
  height: 100%;
  pointer-events: none;
  transform: translate(-50%, -50%);
}

.firework {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 15px;
  height: 15px;
  background: #ffd700;
  border-radius: 50%;
  animation: fireworkExplode 1s ease-out infinite;
}

@keyframes fireworkExplode {
  0% {
    transform: translate(-50%, -50%) scale(0);
    opacity: 1;
  }
  100% {
    transform: translate(calc(-50% + var(--fw-x, 0px)), calc(-50% + var(--fw-y, 0px))) scale(1);
    opacity: 0;
  }
}

.start-hint, .shaking-hint {
  text-align: center;
  padding: 15px 30px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 25px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.start-hint p, .shaking-hint p {
  color: #a0a0a0;
  margin: 0;
  font-size: 0.95rem;
}

.shake-animation {
  margin-bottom: 10px;
}

.shake-animation span {
  font-size: 2rem;
  display: inline-block;
  animation: shakeIcon 0.3s ease-in-out infinite;
}

@keyframes shakeIcon {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(-15deg); }
  75% { transform: rotate(15deg); }
}

.ball-fly-enter-active {
  transition: all 0.3s ease;
}

.ball-fly-enter-from {
  opacity: 0;
  transform: scale(0);
}

.prize-reveal-enter-active {
  transition: all 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.prize-reveal-enter-from {
  opacity: 0;
  transform: translate(-50%, -50%) scale(0.5);
}

@media (max-width: 480px) {
  .box-body {
    width: 160px;
    height: 140px;
  }
  
  .box-top {
    width: 170px;
    left: 0;
  }
  
  .label-icon {
    font-size: 2rem;
  }
  
  .label-text {
    font-size: 1rem;
  }
  
  .slot-hole {
    width: 22px;
    height: 10px;
  }
  
  .deco-circle {
    width: 25px;
    height: 25px;
  }
  
  .flying-prize-ball {
    width: 80px;
    height: 80px;
  }
  
  .ball-inner .ball-emoji {
    font-size: 2.5rem;
  }
  
  .prize-reveal-card {
    min-width: 200px;
    padding: 20px;
  }
  
  .prize-emoji-large {
    font-size: 4rem;
  }
  
  .prize-name-large {
    font-size: 1.2rem;
  }
}
</style>
