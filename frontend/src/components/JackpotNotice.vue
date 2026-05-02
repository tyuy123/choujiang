<template>
  <Transition name="slide-fade">
    <div v-if="isVisible" class="jackpot-notice">
      <div class="notice-content">
        <span class="sparkle">✨</span>
        <span class="notice-text">{{ message }}</span>
        <span class="sparkle">✨</span>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  visible: boolean
  username: string
  prizeName: string
}>()

const isVisible = ref(false)
const message = ref('')

watch(
  () => props.visible,
  (newVal) => {
    if (newVal && props.username && props.prizeName) {
      message.value = `恭喜 ${props.username} 中得 ${props.prizeName} 大奖，大家快来抽奖啊，下一个拿大奖的就是你！`
      isVisible.value = true
      
      setTimeout(() => {
        isVisible.value = false
      }, 8000)
    }
  }
)
</script>

<style scoped>
.jackpot-notice {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 9999;
  background: linear-gradient(90deg, 
    rgba(255, 71, 87, 0.95) 0%, 
    rgba(255, 107, 107, 0.95) 25%,
    rgba(255, 215, 0, 0.95) 50%,
    rgba(255, 107, 107, 0.95) 75%,
    rgba(255, 71, 87, 0.95) 100%
  );
  box-shadow: 0 4px 20px rgba(255, 71, 87, 0.5);
  animation: shimmer 3s infinite, bounce 0.5s ease-in-out;
}

@keyframes shimmer {
  0% {
    background-position: -200% center;
  }
  100% {
    background-position: 200% center;
  }
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

.notice-content {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 20px;
  gap: 15px;
  min-height: 50px;
}

.sparkle {
  font-size: 1.5rem;
  animation: sparkle 1.5s infinite;
}

@keyframes sparkle {
  0%, 100% {
    transform: scale(1) rotate(0deg);
    opacity: 1;
  }
  50% {
    transform: scale(1.3) rotate(180deg);
    opacity: 0.7;
  }
}

.notice-text {
  font-size: 1.1rem;
  font-weight: bold;
  color: #fff;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
  letter-spacing: 1px;
}

.slide-fade-enter-active {
  transition: all 0.5s ease-out;
}

.slide-fade-leave-active {
  transition: all 0.3s ease-in;
}

.slide-fade-enter-from {
  transform: translateY(-100%);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateY(-100%);
  opacity: 0;
}

@media (max-width: 768px) {
  .notice-text {
    font-size: 0.9rem;
    letter-spacing: 0.5px;
  }
  
  .sparkle {
    font-size: 1.2rem;
  }
  
  .notice-content {
    padding: 10px 15px;
    gap: 10px;
  }
}
</style>
