<template>
  <div class="auth-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <div class="auth-card">
      <div class="auth-header">
        <h1 class="glow-text">🎰 幸运大转盘 🎰</h1>
        <p class="subtitle">欢迎回来！请登录您的账户</p>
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
          <label class="form-label" for="username">用户名</label>
          <input 
            id="username"
            v-model="credentials.username"
            type="text"
            class="form-input"
            placeholder="请输入用户名"
            required
          />
        </div>
        
        <div class="form-group" v-if="loginType === 'phone'">
          <label class="form-label" for="phone">手机号</label>
          <input 
            id="phone"
            v-model="credentials.phone"
            type="tel"
            class="form-input"
            placeholder="请输入手机号"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="password">密码</label>
          <input 
            id="password"
            v-model="credentials.password"
            type="password"
            class="form-input"
            placeholder="请输入密码"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="captcha">验证码</label>
          <div class="captcha-container">
            <input 
              id="captcha"
              v-model="credentials.captcha"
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
        
        <button 
          type="submit" 
          class="submit-button glow-button"
          :disabled="isLoading"
        >
          <span v-if="!isLoading">登 录</span>
          <span v-else>登录中...</span>
        </button>
      </form>
      
      <div class="auth-footer">
        <p>还没有账户？<router-link to="/register" class="auth-link">立即注册</router-link></p>
      </div>
      
      <div class="demo-info">
        <p>测试账户：</p>
        <p>管理员：admin / admin123</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loginType = ref<'username' | 'phone'>('username')
const credentials = ref({
  username: '',
  phone: '',
  password: '',
  captcha: ''
})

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

const handleLogin = async () => {
  const loginData = {
    password: credentials.value.password,
    captcha: credentials.value.captcha
  }
  
  if (loginType.value === 'username') {
    Object.assign(loginData, { username: credentials.value.username })
  } else {
    Object.assign(loginData, { phone: credentials.value.phone })
  }
  
  const success = await userStore.login(loginData as any)
  
  if (success) {
    const redirect = route.query.redirect as string || '/lottery'
    router.push(redirect)
  } else {
    // 登录失败时刷新验证码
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

.error-message {
  background: rgba(255, 107, 107, 0.1);
  border: 1px solid rgba(255, 107, 107, 0.3);
  color: #ff6b6b;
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
