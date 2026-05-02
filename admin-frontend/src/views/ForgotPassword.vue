<template>
  <div class="auth-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <div class="auth-card">
      <div class="auth-header">
        <h1 class="glow-text">🔑 重置密码 🔑</h1>
        <p class="subtitle">通过手机号重置您的密码</p>
      </div>
      
      <form @submit.prevent="handleResetPassword" class="auth-form">
        <div class="form-group">
          <label class="form-label" for="phone">手机号 <span class="required">*</span></label>
          <input 
            id="phone"
            v-model="formData.phone"
            type="tel"
            class="form-input"
            placeholder="请输入11位手机号"
            required
            maxlength="11"
            :disabled="isLoading"
          />
          <p v-if="phoneError" class="field-error">{{ phoneError }}</p>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="smsCode">短信验证码 <span class="required">*</span></label>
          <div class="sms-input-group">
            <input 
              id="smsCode"
              v-model="formData.sms_code"
              type="text"
              class="form-input sms-input"
              placeholder="请输入6位验证码"
              required
              maxlength="6"
              :disabled="isLoading"
            />
            <button 
              type="button" 
              class="sms-button"
              :disabled="isSending || countdown > 0 || !formData.phone"
              @click="sendSmsCode"
            >
              {{ countdown > 0 ? `${countdown}s后重试` : (isSending ? '发送中...' : '获取验证码') }}
            </button>
          </div>
          <p v-if="smsError" class="field-error">{{ smsError }}</p>
          <p v-if="smsMessage" class="field-info">{{ smsMessage }}</p>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="newPassword">新密码</label>
          <input 
            id="newPassword"
            v-model="formData.new_password"
            type="password"
            class="form-input"
            placeholder="请输入新密码（至少6位）"
            required
            :disabled="isLoading"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="confirmPassword">确认新密码</label>
          <input 
            id="confirmPassword"
            v-model="formData.confirm_password"
            type="password"
            class="form-input"
            placeholder="请再次输入新密码"
            required
            :disabled="isLoading"
          />
          <p v-if="passwordError" class="field-error">{{ passwordError }}</p>
        </div>
        
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
        
        <div v-if="successMessage" class="success-message">
          {{ successMessage }}
        </div>
        
        <button 
          type="submit" 
          class="submit-button glow-button"
          :disabled="isLoading"
        >
          <span v-if="!isLoading">重置密码</span>
          <span v-else">密码重置中...</span>
        </button>
      </form>
      
      <div class="auth-footer">
        <p>想起密码了？<router-link to="/login" class="auth-link">立即登录</router-link></p>
      </div>
      
      <div class="demo-info">
        <p>测试提示：</p>
        <p>万能短信验证码：<span class="highlight">111111</span></p>
        <p>（发送验证码后，可直接使用 111111 进行验证）</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { SendSmsCaptchaRequest, ResetPasswordRequest } from '../types'
import api from '../api'

const router = useRouter()

const formData = reactive({
  phone: '',
  sms_code: '',
  new_password: '',
  confirm_password: ''
})

const isLoading = ref(false)
const isSending = ref(false)
const countdown = ref(0)
const phoneError = ref('')
const passwordError = ref('')
const smsError = ref('')
const smsMessage = ref('')
const error = ref('')
const successMessage = ref('')

let countdownTimer: ReturnType<typeof setInterval> | null = null

const getStarStyle = (i: number) => {
  const left = Math.random() * 100
  const top = Math.random() * 100
  const delay = Math.random() * 3
  const size = Math.random() * 3 + 1
  return {
    left: `${left}%`,
    top: `${top}%`,
    animationDelay: `${delay}s`,
    width: `${size}px`,
    height: `${size}px`
  }
}

const validatePhone = () => {
  const phone = formData.phone
  if (!phone) {
    phoneError.value = ''
    return false
  }
  if (!/^1[3-9]\d{9}$/.test(phone)) {
    phoneError.value = '请输入有效的手机号'
    return false
  }
  phoneError.value = ''
  return true
}

const validatePassword = () => {
  if (formData.new_password && formData.confirm_password) {
    if (formData.new_password !== formData.confirm_password) {
      passwordError.value = '两次输入的密码不一致'
      return false
    }
    if (formData.new_password.length < 6) {
      passwordError.value = '密码至少需要6位'
      return false
    }
  }
  passwordError.value = ''
  return true
}

const startCountdown = () => {
  countdown.value = 60
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
  countdownTimer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      countdown.value = 0
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
    }
  }, 1000)
}

const sendSmsCode = async () => {
  error.value = ''
  successMessage.value = ''
  smsError.value = ''
  smsMessage.value = ''
  
  if (!validatePhone()) return
  
  isSending.value = true
  
  try {
    const request: SendSmsCaptchaRequest = {
      phone: formData.phone
    }
    
    const response = await api.post('/auth/send-sms-captcha', request)
    
    if (response.data.success) {
      smsMessage.value = response.data.message
      startCountdown()
    } else {
      smsError.value = response.data.message
      if (response.data.wait_seconds > 0) {
        countdown.value = response.data.wait_seconds
        startCountdown()
      }
    }
  } catch (err: any) {
    smsError.value = err.response?.data?.detail || '发送验证码失败'
  } finally {
    isSending.value = false
  }
}

const handleResetPassword = async () => {
  error.value = ''
  successMessage.value = ''
  phoneError.value = ''
  passwordError.value = ''
  smsError.value = ''
  
  if (!validatePhone()) return
  if (!validatePassword()) return
  
  if (!formData.sms_code || formData.sms_code.length !== 6) {
    smsError.value = '请输入6位短信验证码'
    return
  }
  
  isLoading.value = true
  
  try {
    const request: ResetPasswordRequest = {
      phone: formData.phone,
      sms_code: formData.sms_code,
      new_password: formData.new_password
    }
    
    const response = await api.post('/auth/reset-password', request)
    
    if (response.data.success) {
      successMessage.value = '密码重置成功！正在跳转到登录页面...'
      setTimeout(() => {
        router.push('/login')
      }, 2000)
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || '密码重置失败'
  } finally {
    isLoading.value = false
  }
}

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
})
</script>

<style scoped>
.auth-container {
  position: relative;
  width: 100%;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1;
}

.stars-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.star {
  position: absolute;
  background: white;
  border-radius: 50%;
  animation: twinkle 2s infinite alternate;
}

@keyframes twinkle {
  0% {
    opacity: 0.3;
    transform: scale(1);
  }
  100% {
    opacity: 1;
    transform: scale(1.2);
  }
}

.auth-card {
  position: relative;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 40px 50px;
  border-radius: 20px;
  box-shadow: 0 0 50px rgba(255, 215, 0, 0.2),
              0 0 100px rgba(102, 126, 234, 0.1);
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 420px;
  z-index: 1;
}

.auth-header {
  text-align: center;
  margin-bottom: 30px;
}

.auth-header h1 {
  font-size: 2rem;
  color: #ffd700;
  margin-bottom: 10px;
  letter-spacing: 2px;
}

.subtitle {
  font-size: 1rem;
  color: #e0e0e0;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  color: #e0e0e0;
  font-size: 0.9rem;
  font-weight: 500;
}

.required {
  color: #ff6b6b;
}

.form-input {
  padding: 15px 20px;
  border: 2px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
  border-radius: 10px;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: #ffd700;
  background: rgba(255, 215, 0, 0.05);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.form-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.form-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.sms-input-group {
  display: flex;
  gap: 10px;
}

.sms-input {
  flex: 1;
}

.sms-button {
  padding: 15px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 10px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  min-width: 120px;
}

.sms-button:hover:not(:disabled) {
  transform: scale(1.02);
  box-shadow: 0 0 15px rgba(102, 126, 234, 0.5);
}

.sms-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
}

.field-error {
  color: #ff6b6b;
  font-size: 0.85rem;
  margin-top: 5px;
}

.field-info {
  color: #22c55e;
  font-size: 0.85rem;
  margin-top: 5px;
}

.error-message {
  background: rgba(255, 107, 107, 0.1);
  border: 1px solid rgba(255, 107, 107, 0.3);
  color: #ff6b6b;
  padding: 12px 15px;
  border-radius: 10px;
  font-size: 0.9rem;
  text-align: center;
}

.success-message {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
  padding: 12px 15px;
  border-radius: 10px;
  font-size: 0.9rem;
  text-align: center;
}

.submit-button {
  padding: 15px 30px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-top: 10px;
}

.submit-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.auth-footer {
  text-align: center;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.auth-footer p {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.auth-link {
  color: #ffd700;
  text-decoration: none;
  font-weight: 500;
  margin-left: 5px;
}

.auth-link:hover {
  text-decoration: underline;
}

.demo-info {
  margin-top: 20px;
  padding: 15px;
  background: rgba(255, 215, 0, 0.05);
  border-radius: 10px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.demo-info p {
  color: #a0a0a0;
  font-size: 0.8rem;
  text-align: center;
  margin: 3px 0;
}

.highlight {
  color: #ffd700;
  font-weight: bold;
}

@media (max-width: 480px) {
  .auth-card {
    padding: 30px 25px;
    margin: 10px;
  }
  
  .auth-header h1 {
    font-size: 1.5rem;
  }
  
  .sms-input-group {
    flex-direction: column;
  }
  
  .sms-button {
    width: 100%;
  }
}
</style>
