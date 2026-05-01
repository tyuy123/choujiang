<template>
  <div class="captcha-group">
    <div class="captcha-row">
      <input 
        :id="inputId"
        v-model="captchaCode"
        type="text"
        class="form-input captcha-input"
        placeholder="请输入验证码"
        :required="required"
        maxlength="4"
      />
      <div 
        class="captcha-image"
        @click="refreshCaptcha"
        :title="refreshTitle"
      >
        <img v-if="captchaImage" :src="captchaImage" alt="验证码" />
        <span v-else class="captcha-loading">加载中...</span>
      </div>
    </div>
    <p v-if="error" class="field-error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import api from '../api'

const props = defineProps<{
  inputId?: string
  required?: boolean
  refreshTitle?: string
}>()

const emit = defineEmits<{
  (e: 'update:captchaId', value: string): void
  (e: 'update:captchaCode', value: string): void
}>()

const captchaImage = ref<string>('')
const captchaId = ref<string>('')
const captchaCode = ref<string>('')

watch(captchaId, (newVal) => {
  emit('update:captchaId', newVal)
})

watch(captchaCode, (newVal) => {
  emit('update:captchaCode', newVal)
})

const error = ref<string>('')

const refreshCaptcha = async () => {
  error.value = ''
  try {
    const response = await api.get('/auth/captcha', {
      responseType: 'blob'
    })
    const newCaptchaId = response.headers['x-captcha-id']
    if (newCaptchaId) {
      captchaId.value = newCaptchaId
    }
    const blob = new Blob([response.data], { type: 'image/png' })
    captchaImage.value = URL.createObjectURL(blob)
  } catch (err) {
    console.error('Failed to load captcha:', err)
    captchaImage.value = ''
  }
}

onMounted(() => {
  refreshCaptcha()
})

defineExpose({
  refresh: refreshCaptcha
})
</script>

<style scoped>
.captcha-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.captcha-row {
  display: flex;
  gap: 10px;
}

.captcha-input {
  flex: 1;
  padding: 15px 20px;
  border: 2px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
  border-radius: 10px;
  font-size: 1rem;
  transition: all 0.3s ease;
  text-transform: uppercase;
  letter-spacing: 2px;
}

.captcha-input:focus {
  outline: none;
  border-color: #ffd700;
  background: rgba(255, 215, 0, 0.05);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.captcha-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
  letter-spacing: normal;
}

.captcha-image {
  width: 160px;
  height: 50px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  border-radius: 10px;
  overflow: hidden;
  cursor: pointer;
  background: rgba(255, 215, 0, 0.05);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.captcha-image:hover {
  border-color: rgba(255, 215, 0, 0.6);
  box-shadow: 0 0 10px rgba(255, 215, 0, 0.2);
}

.captcha-image img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.captcha-loading {
  color: #a0a0a0;
  font-size: 0.85rem;
}

.field-error {
  color: #ff6b6b;
  font-size: 0.85rem;
  margin-top: 5px;
}
</style>
