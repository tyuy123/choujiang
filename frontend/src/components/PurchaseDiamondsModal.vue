<template>
  <div v-if="visible" class="modal-overlay" @click.self="handleClose">
    <div class="modal-content">
      <div class="modal-header">
        <h2 class="modal-title">💎 购买钻石 💎</h2>
        <button class="close-btn" @click="handleClose">×</button>
      </div>
      
      <div class="purchase-info">
        <p class="info-text">购买比例：<span class="highlight">1元 = 100钻石</span></p>
      </div>
      
      <div class="options-grid">
        <div 
          v-for="option in purchaseOptions" 
          :key="option.amount"
          class="option-card"
          :class="{ 'selected': selectedAmount === option.amount, 'popular': option.popular }"
          @click="selectOption(option.amount)"
        >
          <div v-if="option.popular" class="popular-badge">最受欢迎</div>
          <div class="option-amount">
            <span class="yuan">¥{{ option.amount }}</span>
          </div>
          <div class="option-diamonds">
            <span class="diamond-icon">💎</span>
            <span class="diamond-count">{{ option.diamonds.toLocaleString() }}</span>
          </div>
        </div>
        
        <div class="option-card custom-option" :class="{ 'selected': isCustomSelected }">
          <div class="custom-header">
            <span class="custom-title">自定义金额</span>
          </div>
          <div class="custom-input-wrapper">
            <span class="currency">¥</span>
            <input 
              v-model.number="customAmount"
              type="number"
              class="custom-input"
              min="1"
              placeholder="输入金额"
              @input="handleCustomInput"
              @focus="selectCustom"
            />
          </div>
          <div v-if="customAmount > 0" class="custom-diamonds">
            获得 <span class="highlight">{{ (customAmount * 100).toLocaleString() }}</span> 钻石
          </div>
        </div>
      </div>
      
      <div class="selected-summary" v-if="selectedAmount > 0 || customAmount > 0">
        <div class="summary-item">
          <span class="summary-label">购买金额：</span>
          <span class="summary-value highlight">¥{{ displayAmount }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">获得钻石：</span>
          <span class="summary-value highlight">💎 {{ displayDiamonds.toLocaleString() }}</span>
        </div>
      </div>
      
      <div v-if="error" class="error-message">
        {{ error }}
      </div>
      
      <button 
        class="purchase-button glow-button"
        :disabled="isPurchasing || (selectedAmount <= 0 && customAmount <= 0)"
        @click="handlePurchase"
      >
        <span v-if="!isPurchasing">立即购买</span>
        <span v-else>购买中...</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useUserStore } from '../stores/userStore'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

const userStore = useUserStore()

const purchaseOptions = [
  { amount: 100, diamonds: 10000, popular: false },
  { amount: 200, diamonds: 20000, popular: false },
  { amount: 500, diamonds: 50000, popular: true },
  { amount: 1000, diamonds: 100000, popular: false },
  { amount: 2000, diamonds: 200000, popular: false },
  { amount: 5000, diamonds: 500000, popular: false },
]

const selectedAmount = ref(0)
const customAmount = ref(0)
const isCustomSelected = ref(false)
const isPurchasing = ref(false)
const error = ref<string | null>(null)

const displayAmount = computed(() => {
  if (isCustomSelected.value && customAmount.value > 0) {
    return customAmount.value
  }
  return selectedAmount.value
})

const displayDiamonds = computed(() => {
  return displayAmount.value * 100
})

const selectOption = (amount: number) => {
  selectedAmount.value = amount
  isCustomSelected.value = false
  customAmount.value = 0
  error.value = null
}

const selectCustom = () => {
  selectedAmount.value = 0
  isCustomSelected.value = true
  error.value = null
}

const handleCustomInput = () => {
  if (customAmount.value < 0) {
    customAmount.value = 0
  }
  error.value = null
}

const handleClose = () => {
  emit('update:visible', false)
  selectedAmount.value = 0
  customAmount.value = 0
  isCustomSelected.value = false
  error.value = null
}

const handlePurchase = async () => {
  const amount = isCustomSelected.value ? customAmount.value : selectedAmount.value
  
  if (amount <= 0) {
    error.value = '请选择或输入购买金额'
    return
  }
  
  isPurchasing.value = true
  error.value = null
  
  const success = await userStore.purchaseDiamonds(amount)
  
  if (success) {
    emit('success')
    handleClose()
  } else {
    error.value = userStore.error || '购买失败，请稍后重试'
  }
  
  isPurchasing.value = false
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  backdrop-filter: blur(5px);
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal-content {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  padding: 30px;
  border-radius: 20px;
  width: 100%;
  max-width: 550px;
  max-height: 90vh;
  overflow-y: auto;
  border: 2px solid rgba(255, 215, 0, 0.3);
  box-shadow: 0 0 50px rgba(255, 215, 0, 0.3);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.modal-title {
  color: #ffd700;
  font-size: 1.5rem;
  margin: 0;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
}

.close-btn {
  width: 36px;
  height: 36px;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  border-radius: 50%;
  color: #a0a0a0;
  font-size: 1.5rem;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(255, 107, 107, 0.2);
  color: #ff6b6b;
}

.purchase-info {
  text-align: center;
  padding: 15px;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(102, 126, 234, 0.1) 100%);
  border-radius: 10px;
  margin-bottom: 25px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.info-text {
  color: #e0e0e0;
  font-size: 1rem;
  margin: 0;
}

.highlight {
  color: #ffd700;
  font-weight: bold;
}

.options-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
  margin-bottom: 25px;
}

.option-card {
  position: relative;
  padding: 15px 10px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
}

.option-card:hover {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.4);
  transform: translateY(-3px);
}

.option-card.selected {
  background: rgba(255, 215, 0, 0.15);
  border-color: #ffd700;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.3);
}

.option-card.popular {
  border-color: rgba(168, 85, 247, 0.4);
}

.option-card.popular.selected {
  border-color: #a855f7;
  box-shadow: 0 0 20px rgba(168, 85, 247, 0.3);
}

.popular-badge {
  position: absolute;
  top: -8px;
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, #a855f7 0%, #7c3aed 100%);
  color: white;
  padding: 2px 12px;
  border-radius: 10px;
  font-size: 0.7rem;
  font-weight: bold;
  white-space: nowrap;
}

.option-amount {
  margin-bottom: 8px;
}

.yuan {
  color: #ffd700;
  font-size: 1.5rem;
  font-weight: bold;
}

.option-diamonds {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.diamond-icon {
  font-size: 1.2rem;
}

.diamond-count {
  color: #e0e0e0;
  font-size: 0.9rem;
  font-weight: 500;
}

.custom-option {
  grid-column: span 3;
  padding: 20px;
}

.custom-header {
  margin-bottom: 10px;
}

.custom-title {
  color: #e0e0e0;
  font-weight: 500;
}

.custom-input-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 10px;
}

.currency {
  color: #ffd700;
  font-size: 1.5rem;
  font-weight: bold;
}

.custom-input {
  width: 150px;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  color: #fff;
  font-size: 1.2rem;
  text-align: center;
  font-weight: bold;
}

.custom-input:focus {
  outline: none;
  border-color: #ffd700;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.custom-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
  font-weight: normal;
}

.custom-diamonds {
  color: #a0a0a0;
  font-size: 0.9rem;
  text-align: center;
}

.selected-summary {
  padding: 15px 20px;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(102, 126, 234, 0.1) 100%);
  border-radius: 10px;
  margin-bottom: 20px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 5px 0;
}

.summary-label {
  color: #a0a0a0;
}

.summary-value {
  font-size: 1.1rem;
}

.error-message {
  background: rgba(255, 107, 107, 0.1);
  border: 1px solid rgba(255, 107, 107, 0.3);
  color: #ff6b6b;
  padding: 12px 15px;
  border-radius: 10px;
  font-size: 0.9rem;
  text-align: center;
  margin-bottom: 20px;
}

.purchase-button {
  width: 100%;
  padding: 15px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  text-transform: uppercase;
  letter-spacing: 1px;
  transition: all 0.3s ease;
}

.purchase-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.purchase-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

@media (max-width: 550px) {
  .modal-content {
    margin: 15px;
    padding: 20px;
  }
  
  .options-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .custom-option {
    grid-column: span 2;
  }
  
  .modal-title {
    font-size: 1.3rem;
  }
}
</style>
