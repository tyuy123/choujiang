<template>
  <Transition name="modal">
    <div v-if="visible" class="modal-overlay" @click.self="handleClose">
      <div class="modal-container">
        <div class="modal-body">
          <div class="prize-icon">
            <span class="main-icon">🎁</span>
            <span class="sparkle-icon1">✨</span>
            <span class="sparkle-icon2">✨</span>
          </div>
          
          <h2 class="modal-title">
            恭喜您中得神秘大奖！
          </h2>
          
          <div class="prize-info">
            <p class="prize-desc">
              您在幸运圆盘抽奖中同时抽中了
              <span class="highlight-prize">{{ duplicatePrizeName }}</span>！
            </p>
            <p class="bonus-desc">
              获得额外奖励：<span class="highlight-text">九宫格免费10连抽</span>
            </p>
          </div>
          
          <div class="modal-footer">
            <button class="confirm-btn" @click="handleConfirm">
              <span class="btn-icon">🎯</span>
              确定，前往九宫格
            </button>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
const props = defineProps<{
  visible: boolean
  duplicatePrizeName: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'confirm'): void
  (e: 'update:visible', value: boolean): void
}>()

const handleClose = () => {
  emit('update:visible', false)
  emit('close')
}

const handleConfirm = () => {
  emit('update:visible', false)
  emit('confirm')
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 20px;
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-container {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.98) 0%, rgba(22, 33, 62, 0.98) 100%);
  border-radius: 25px;
  max-width: 450px;
  width: 100%;
  border: 3px solid rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 60px rgba(255, 215, 0, 0.4),
              0 0 120px rgba(255, 71, 87, 0.2);
  position: relative;
  overflow: hidden;
}

.modal-container::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255, 215, 0, 0.1) 0%, transparent 60%);
  animation: rotate 20s linear infinite;
  pointer-events: none;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.modal-body {
  padding: 40px 30px;
  text-align: center;
  position: relative;
  z-index: 1;
}

.prize-icon {
  position: relative;
  display: inline-block;
  margin-bottom: 20px;
}

.main-icon {
  font-size: 5rem;
  display: block;
  animation: bounce 1s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0) scale(1);
  }
  50% {
    transform: translateY(-15px) scale(1.05);
  }
}

.sparkle-icon1, .sparkle-icon2 {
  position: absolute;
  font-size: 1.5rem;
  animation: sparkle 1.5s ease-in-out infinite;
}

.sparkle-icon1 {
  top: 0;
  left: -20px;
  animation-delay: 0s;
}

.sparkle-icon2 {
  top: 10px;
  right: -20px;
  animation-delay: 0.5s;
}

@keyframes sparkle {
  0%, 100% {
    transform: scale(0.8) rotate(0deg);
    opacity: 0.5;
  }
  50% {
    transform: scale(1.3) rotate(180deg);
    opacity: 1;
  }
}

.modal-title {
  font-size: 1.8rem;
  color: #ffd700;
  margin: 0 0 25px 0;
  text-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
  animation: glow 2s ease-in-out infinite;
}

@keyframes glow {
  0%, 100% {
    text-shadow: 0 0 20px rgba(255, 215, 0, 0.6);
  }
  50% {
    text-shadow: 0 0 30px rgba(255, 215, 0, 1),
                 0 0 60px rgba(255, 215, 0, 0.5);
  }
}

.prize-info {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 25px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.prize-desc {
  color: #e0e0e0;
  font-size: 1rem;
  margin: 0 0 10px 0;
  line-height: 1.6;
}

.highlight-prize {
  color: #ffd700;
  font-weight: bold;
  background: rgba(255, 215, 0, 0.1);
  padding: 2px 8px;
  border-radius: 5px;
}

.bonus-desc {
  color: #a0a0a0;
  font-size: 0.95rem;
  margin: 0;
}

.highlight-text {
  color: #22c55e;
  font-weight: bold;
  font-size: 1.1rem;
}

.modal-footer {
  display: flex;
  justify-content: center;
}

.confirm-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  padding: 15px 40px;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.confirm-btn:hover {
  transform: translateY(-3px) scale(1.02);
  box-shadow: 0 8px 30px rgba(255, 215, 0, 0.6);
}

.confirm-btn:active {
  transform: translateY(0) scale(0.98);
}

.btn-icon {
  font-size: 1.3rem;
}

.modal-enter-active {
  animation: modal-in 0.4s ease-out;
}

.modal-leave-active {
  animation: modal-out 0.3s ease-in;
}

@keyframes modal-in {
  0% {
    opacity: 0;
    transform: scale(0.8) translateY(30px);
  }
  70% {
    transform: scale(1.05) translateY(-5px);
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
    transform: scale(0.9) translateY(-20px);
  }
}

@media (max-width: 480px) {
  .modal-body {
    padding: 30px 20px;
  }
  
  .modal-title {
    font-size: 1.5rem;
  }
  
  .main-icon {
    font-size: 4rem;
  }
  
  .prize-info {
    padding: 15px;
  }
  
  .confirm-btn {
    padding: 12px 30px;
    font-size: 1rem;
  }
}
</style>
