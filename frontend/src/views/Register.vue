<template>
  <div class="auth-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <div class="auth-card">
      <div class="auth-header">
        <h1 class="glow-text">🎉 注册账户 🎉</h1>
        <p class="subtitle">创建账户，立送100积分！</p>
      </div>
      
      <form @submit.prevent="handleRegister" class="auth-form">
        <div class="form-group">
          <label class="form-label" for="username">用户名</label>
          <input 
            id="username"
            v-model="formData.username"
            type="text"
            class="form-input"
            placeholder="请输入用户名（至少2个字符）"
            required
          />
        </div>
        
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
          />
          <p v-if="phoneError" class="field-error">{{ phoneError }}</p>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="password">密码</label>
          <input 
            id="password"
            v-model="formData.password"
            type="password"
            class="form-input"
            placeholder="请输入密码（至少6位）"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="confirmPassword">确认密码</label>
          <input 
            id="confirmPassword"
            v-model="formData.confirmPassword"
            type="password"
            class="form-input"
            placeholder="请再次输入密码"
            required
          />
          <p v-if="passwordError" class="field-error">{{ passwordError }}</p>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="captcha">验证码</label>
          <div class="captcha-container">
            <input 
              id="captcha"
              v-model="formData.captcha"
              type="text"
              class="form-input captcha-input"
              placeholder="请输入验证码"
              maxlength="4"
              required
            />
            <div class="captcha-image">
              <img 
                :src="captchaUrl" 
                @click="refreshCaptcha"
                class="captcha-img"
                alt="验证码"
              />
              <span class="refresh-text" @click="refreshCaptcha">刷新</span>
            </div>
          </div>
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
          <span v-if="!isLoading">注 册</span>
          <span v-else>注册中...</span>
        </button>
      </form>
      
      <div class="auth-footer">
        <p>已有账户？<router-link to="/login" class="auth-link">立即登录</router-link></p>
      </div>
      
      <div class="bonus-info">
        <div class="bonus-icon">🎁</div>
        <p>注册成功即送 <span class="bonus-points">100积分</span>！</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'

const router = useRouter()
const userStore = useUserStore()

const formData = ref({
  username: '',
  phone: '',
  password: '',
  confirmPassword: '',
  captcha: ''
})

const phoneError = ref('')
const passwordError = ref('')
const successMessage = ref('')
const captchaUrl = ref('')

const isLoading = computed(() => userStore.isLoading)
const error = computed(() => userStore.error)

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

const refreshCaptcha = () => {
  const timestamp = new Date().getTime()
  captchaUrl.value = `/api/auth/captcha?${timestamp}`
}

const validatePhone = () => {
  const phone = formData.value.phone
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
  if (formData.value.password && formData.value.confirmPassword) {
    if (formData.value.password !== formData.value.confirmPassword) {
      passwordError.value = '两次输入的密码不一致'
      return false
    }
    if (formData.value.password.length < 6) {
      passwordError.value = '密码至少需要6位'
      return false
    }
  }
  passwordError.value = ''
  return true
}

const handleRegister = async () => {
  phoneError.value = ''
  passwordError.value = ''
  successMessage.value = ''
  
  if (!validatePhone()) return
  if (!validatePassword()) return
  
  const registerData = {
    username: formData.value.username,
    phone: formData.value.phone,
    password: formData.value.password,
    captcha: formData.value.captcha
  }
  
  const success = await userStore.register(registerData)
  
  if (success) {
    successMessage.value = '注册成功！正在跳转到登录页面...'
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } else {
    // 注册失败时刷新验证码
    refreshCaptcha()
  }
}

onMounted(() => {
  refreshCaptcha()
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

.field-error {
  color: #ff6b6b;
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

.bonus-info {
  margin-top: 20px;
  padding: 15px;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(102, 126, 234, 0.1) 100%);
  border-radius: 10px;
  border: 1px solid rgba(255, 215, 0, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.bonus-icon {
  font-size: 1.5rem;
}

.bonus-info p {
  color: #e0e0e0;
  font-size: 0.9rem;
}

.bonus-points {
  color: #ffd700;
  font-weight: bold;
  font-size: 1.1rem;
}

@media (max-width: 480px) {
  .auth-card {
    padding: 30px 25px;
    margin: 10px;
  }
  
  .auth-header h1 {
    font-size: 1.5rem;
  }
  
  .captcha-container {
    flex-direction: column;
    gap: 10px;
  }
  
  .captcha-input {
    flex: 1;
  }
  
  .captcha-image {
    align-self: flex-start;
  }
}

.captcha-container {
  display: flex;
  align-items: center;
  gap: 15px;
}

.captcha-input {
  flex: 1;
}

.captcha-image {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.captcha-img {
  width: 120px;
  height: 40px;
  border-radius: 10px;
  object-fit: cover;
  border: 2px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.captcha-img:hover {
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.refresh-text {
  color: #ffd700;
  font-size: 0.9rem;
  font-weight: 500;
  white-space: nowrap;
  transition: color 0.3s ease;
}

.refresh-text:hover {
  color: #ff8c00;
  text-decoration: underline;
}
</style>
