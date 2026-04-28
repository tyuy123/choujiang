<template>
  <Transition name="modal">
    <div v-if="visible" class="modal-overlay" @click.self="handleClose">
      <div class="modal-container">
        <div class="modal-header">
          <h2 class="modal-title">
            🎰 抽奖结果 🎰
          </h2>
          <button class="close-btn" @click="handleClose">
            ✕
          </button>
        </div>
        
        <div class="modal-body">
          <div v-if="jackpotPrizes.length > 0" class="jackpot-section">
            <div class="jackpot-title">
              <span class="sparkle">🎉</span>
              <span>恭喜获得大奖！</span>
              <span class="sparkle">🎉</span>
            </div>
            <div class="jackpot-prizes">
              <div v-for="prize in jackpotPrizes" :key="prize.index" class="jackpot-prize-item">
                <span class="prize-emoji">{{ prize.prize_emoji }}</span>
                <span class="prize-name">{{ prize.prize_name }}</span>
              </div>
            </div>
          </div>
          
          <div class="stats-section">
            <div class="stat-item">
              <span class="stat-label">抽奖次数</span>
              <span class="stat-value">{{ result.count }} 次</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">消耗钻石</span>
              <span class="stat-value spent">{{ result.total_diamonds_spent }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">获得钻石</span>
              <span class="stat-value earned">{{ result.total_diamonds_earned }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">剩余钻石</span>
              <span class="stat-value remaining">{{ result.remaining_diamonds }}</span>
            </div>
          </div>
          
          <div class="prizes-section">
            <div class="prizes-title">
              所有奖品（共 {{ result.prizes.length }} 件）
            </div>
            <div class="prizes-grid">
              <div 
                v-for="prize in result.prizes" 
                :key="prize.index" 
                class="prize-item"
                :class="{ 'jackpot-item': prize.is_jackpot }"
              >
                <div class="prize-badge">{{ prize.index }}</div>
                <div class="prize-content">
                  <span class="prize-emoji">{{ prize.prize_emoji }}</span>
                  <span class="prize-name">{{ prize.prize_name }}</span>
                </div>
                <div v-if="prize.diamonds_earned > 0" class="prize-diamonds">
                  +{{ prize.diamonds_earned }} 💎
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="confirm-btn" @click="handleClose">
            确定
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { BatchLotteryResult } from '../types'

const props = defineProps<{
  visible: boolean
  result: BatchLotteryResult | null
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'update:visible', value: boolean): void
}>()

const jackpotPrizes = computed(() => {
  return props.result?.jackpot_prizes || []
})

const handleClose = () => {
  emit('update:visible', false)
  emit('close')
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
  overflow-y: auto;
}

.modal-container {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.98) 0%, rgba(22, 33, 62, 0.98) 100%);
  border-radius: 20px;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  border: 2px solid rgba(255, 215, 0, 0.3);
  box-shadow: 0 0 50px rgba(255, 215, 0, 0.2);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 25px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-title {
  font-size: 1.5rem;
  color: #ffd700;
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: #888;
  cursor: pointer;
  transition: all 0.3s;
}

.close-btn:hover {
  color: #ffd700;
}

.modal-body {
  padding: 25px;
}

.jackpot-section {
  background: linear-gradient(135deg, rgba(255, 71, 87, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  border: 2px solid rgba(255, 71, 87, 0.5);
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 20px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 10px rgba(255, 71, 87, 0.3);
  }
  50% {
    box-shadow: 0 0 25px rgba(255, 71, 87, 0.5);
  }
}

.jackpot-title {
  text-align: center;
  font-size: 1.3rem;
  font-weight: bold;
  color: #ff6b6b;
  margin-bottom: 15px;
}

.sparkle {
  animation: sparkle 1.5s infinite;
}

@keyframes sparkle {
  0%, 100% {
    transform: scale(1) rotate(0deg);
  }
  50% {
    transform: scale(1.2) rotate(180deg);
  }
}

.jackpot-prizes {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  justify-content: center;
}

.jackpot-prize-item {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(255, 255, 255, 0.1);
  padding: 10px 20px;
  border-radius: 25px;
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.jackpot-prize-item .prize-emoji {
  font-size: 2rem;
}

.jackpot-prize-item .prize-name {
  color: #ffd700;
  font-weight: bold;
  font-size: 1.1rem;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  margin-bottom: 25px;
}

.stat-item {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  padding: 15px;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.stat-label {
  display: block;
  color: #888;
  font-size: 0.85rem;
  margin-bottom: 5px;
}

.stat-value {
  display: block;
  color: #fff;
  font-size: 1.3rem;
  font-weight: bold;
}

.stat-value.spent {
  color: #ff6b6b;
}

.stat-value.earned {
  color: #22c55e;
}

.stat-value.remaining {
  color: #ffd700;
}

.prizes-section {
  margin-bottom: 10px;
}

.prizes-title {
  font-size: 1rem;
  color: #aaa;
  margin-bottom: 15px;
  text-align: center;
}

.prizes-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  max-height: 250px;
  overflow-y: auto;
  padding-right: 5px;
}

.prizes-grid::-webkit-scrollbar {
  width: 6px;
}

.prizes-grid::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 3px;
}

.prizes-grid::-webkit-scrollbar-thumb {
  background: rgba(255, 215, 0, 0.3);
  border-radius: 3px;
}

.prize-item {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  padding: 12px;
  display: flex;
  align-items: center;
  gap: 10px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  position: relative;
  transition: all 0.3s;
}

.prize-item:hover {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
}

.prize-item.jackpot-item {
  background: linear-gradient(135deg, rgba(255, 71, 87, 0.3) 0%, rgba(255, 107, 107, 0.2) 100%);
  border-color: rgba(255, 71, 87, 0.5);
  animation: glow 2s infinite;
}

@keyframes glow {
  0%, 100% {
    box-shadow: 0 0 5px rgba(255, 71, 87, 0.3);
  }
  50% {
    box-shadow: 0 0 15px rgba(255, 71, 87, 0.5);
  }
}

.prize-badge {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: bold;
  flex-shrink: 0;
}

.prize-content {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.prize-content .prize-emoji {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.prize-content .prize-name {
  color: #fff;
  font-size: 0.85rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.prize-diamonds {
  color: #22c55e;
  font-size: 0.75rem;
  font-weight: bold;
  flex-shrink: 0;
}

.modal-footer {
  padding: 20px 25px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  justify-content: center;
}

.confirm-btn {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  padding: 12px 40px;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.confirm-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.4);
}

.modal-enter-active {
  animation: modal-in 0.3s ease-out;
}

.modal-leave-active {
  animation: modal-out 0.2s ease-in;
}

@keyframes modal-in {
  0% {
    opacity: 0;
    transform: scale(0.9) translateY(20px);
  }
  100% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

@keyframes modal-out {
  0% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
  100% {
    opacity: 0;
    transform: scale(0.9) translateY(20px);
  }
}

@media (max-width: 480px) {
  .modal-overlay {
    padding: 10px;
  }
  
  .modal-header {
    padding: 15px 20px;
  }
  
  .modal-title {
    font-size: 1.2rem;
  }
  
  .modal-body {
    padding: 20px;
  }
  
  .stats-section {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  
  .prizes-grid {
    grid-template-columns: 1fr;
  }
  
  .jackpot-prizes {
    flex-direction: column;
    align-items: center;
  }
  
  .modal-footer {
    padding: 15px 20px;
  }
}
</style>
