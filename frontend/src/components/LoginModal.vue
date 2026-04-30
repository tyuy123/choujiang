<template>
  <div v-if="visible" class="modal-overlay" @click.self="handleClose">
    <div class="modal-content">
      <button class="close-button" @click="handleClose">×</button>
      
      <div class="modal-header">
        <h2 class="glow-text">🎰 登录账户</h2>
        <p class="subtitle">登录后即可参与抽奖</p>
      </div>
      
      <form @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <label class="form-label">登录方式</label>
          <div class="login-tabs">
            <button 
              type="button" 
              class="tab-button"
              :class="{ active: loginType === 'username' }"
              @click="loginType = 'username'"
            >
              用户名
            </button>
            <button 
              type="button" 
              class="tab-button"
              :class="{ active: loginType === 'phone' }"
              @click="loginType = 'phone'"
            >
              手机号
            </button>
          </div>
        </div>
        
        <div class="form-group" v-if="loginType === 'username'">
          <label class="form-label" for="modal-username">用户名</label>
          <input 
            id="modal-username"
            v-model="credentials.username"
            type="text"
            class="form-input"
            placeholder="请输入用户名"
            required
          />
        </div>
        
        <div class="form-group" v-if="loginType === 'phone'">
          <label class="form-label" for="modal-phone">手机号</label>
          <input 
            id="modal-phone"
            v-model="credentials.phone"
            type="tel"
            class="form-input"
            placeholder="请输入手机号"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="modal-password">密码</label>
          <input 
            id="modal-password"
            v-model="credentials.password"
            type="password"
            class="form-input"
            placeholder="请输入密码"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">验证码</label>
          <CaptchaInput 
            ref="captchaRef"
            inputId="modal-captcha"
            v-model:captchaId="captchaId"
            v-model:captchaCode="captchaCode"
            refreshTitle="点击刷新验证码"
          />
        </div>
        
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
        
        <button 
          type="submit" 
          class="submit-button glow-button"
          :disabled="isLoading"
        >
          <span v-if="!isLoading">登 录</span>
          <span v-else>登录中...</span>
        </button>
      </form>
      
      <div class="modal-footer">
        <p>还没有账户？<button class="register-link" @click="goToRegister">立即注册</button></p>
      </div>
      
      <div class="demo-info">
        <p>测试账户：admin / admin123</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import CaptchaInput from './CaptchaInput.vue'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

const router = useRouter()
const userStore = useUserStore()

const loginType = ref<'username' | 'phone'>('username')
const credentials = ref({
  username: '',
  phone: '',
  password: ''
})

const captchaId = ref('')
const captchaCode = ref('')
const captchaRef = ref<InstanceType<typeof CaptchaInput> | null>(null)

const isLoading = computed(() => userStore.isLoading)
const error = computed(() => userStore.error)

watch(() => props.visible, (newVal) => {
  if (newVal) {
    credentials.value = { username: '', phone: '', password: '' }
    if (captchaRef.value) {
      captchaRef.value.refresh()
    }
  }
})

const handleClose = () => {
  emit('update:visible', false)
}

const goToRegister = () => {
  emit('update:visible', false)
  router.push('/register')
}

const handleLogin = async () => {
  const loginData = {
    password: credentials.value.password,
    captcha_id: captchaId.value,
    captcha_code: captchaCode.value
  }
  
  if (loginType.value === 'username') {
    Object.assign(loginData, { username: credentials.value.username })
  } else {
    Object.assign(loginData, { phone: credentials.value.phone })
  }
  
  const success = await userStore.login(loginData as any)
  
  if (success) {
    emit('update:visible', false)
    emit('success')
  } else {
    if (captchaRef.value) {
      captchaRef.value.refresh()
    }
  }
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
  z-index: 2000;
  backdrop-filter: blur(5px);
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal-content {
  position: relative;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.98) 0%, rgba(22, 33, 62, 0.98) 100%);
  padding: 40px 50px;
  border-radius: 20px;
  box-shadow: 0 0 50px rgba(255, 215, 0, 0.3),
              0 0 100px rgba(102, 126, 234, 0.2);
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 420px;
  animation: modalPopIn 0.4s ease-out;
}

@keyframes modalPopIn {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  70% {
    transform: scale(1.05);
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.close-button {
  position: absolute;
  top: 15px;
  right: 20px;
  background: transparent;
  border: none;
  color: #a0a0a0;
  font-size: 2rem;
  cursor: pointer;
  line-height: 1;
  transition: color 0.3s ease;
}

.close-button:hover {
  color: #ffd700;
}

.modal-header {
  text-align: center;
  margin-bottom: 30px;
}

.modal-header h2 {
  font-size: 1.8rem;
  color: #ffd700;
  margin-bottom: 10px;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 0.95rem;
  color: #a0a0a0;
  margin: 0;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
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

.login-tabs {
  display: flex;
  gap: 10px;
}

.tab-button {
  flex: 1;
  padding: 10px 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  background: transparent;
  color: #e0e0e0;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.tab-button:hover {
  border-color: rgba(255, 215, 0, 0.6);
}

.tab-button.active {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border-color: #ffd700;
  font-weight: bold;
}

.form-input {
  padding: 14px 18px;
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
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.form-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.error-message {
  background: rgba(255, 107, 107, 0.1);
  border: 1px solid rgba(255, 107, 107, 0.3);
  color: #ff6b6b;
  padding: 10px 15px;
  border-radius: 10px;
  font-size: 0.85rem;
  text-align: center;
}

.submit-button {
  padding: 14px 30px;
  font-size: 1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  letter-spacing: 1px;
  margin-top: 5px;
}

.submit-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.modal-footer {
  text-align: center;
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-footer p {
  color: #a0a0a0;
  font-size: 0.85rem;
  margin: 0;
}

.register-link {
  background: transparent;
  border: none;
  color: #ffd700;
  text-decoration: none;
  font-weight: 500;
  cursor: pointer;
  font-size: 0.85rem;
}

.register-link:hover {
  text-decoration: underline;
}

.demo-info {
  margin-top: 15px;
  padding: 12px;
  background: rgba(255, 215, 0, 0.03);
  border-radius: 8px;
  border: 1px solid rgba(255, 215, 0, 0.1);
}

.demo-info p {
  color: #a0a0a0;
  font-size: 0.75rem;
  text-align: center;
  margin: 0;
}

.glow-text {
  animation: glowPulse 2s ease-in-out infinite;
}

@keyframes glowPulse {
  0%, 100% {
    text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
  }
  50% {
    text-shadow: 0 0 20px rgba(255, 215, 0, 0.8),
                 0 0 30px rgba(255, 140, 0, 0.5);
  }
}

.glow-button {
  position: relative;
}

.glow-button::after {
  content: '';
  position: absolute;
  top: -5px;
  left: -5px;
  right: -5px;
  bottom: -5px;
  background: linear-gradient(135deg, #ffd700, #ff8c00);
  border-radius: 15px;
  z-index: -1;
  opacity: 0;
  filter: blur(10px);
  transition: opacity 0.3s ease;
}

.glow-button:not(:disabled):hover::after {
  opacity: 0.5;
}

@media (max-width: 480px) {
  .modal-content {
    padding: 30px 25px;
    margin: 15px;
  }
  
  .modal-header h2 {
    font-size: 1.4rem;
  }
}
</style>
