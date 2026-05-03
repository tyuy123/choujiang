<template>
  <div class="orders-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">📦 我的订单</h1>
      </div>
      <div class="nav-right">
        <router-link to="/profile" class="nav-link">个人中心</router-link>
        <router-link to="/lottery-list" class="nav-link">抽奖列表</router-link>
        <router-link v-if="userStore.isAdmin" to="/admin" class="nav-link">后台管理</router-link>
        <button @click="handleLogout" class="logout-button">退出</button>
      </div>
    </nav>
    
    <div class="main-content">
      <div class="orders-card">
        <div class="tabs">
          <button 
            v-for="tab in tabs" 
            :key="tab.value"
            class="tab-btn"
            :class="{ active: currentTab === tab.value }"
            @click="switchTab(tab.value)"
          >
            {{ tab.label }}
          </button>
        </div>
        
        <div v-if="isLoading" class="loading-state">
          <span>加载中...</span>
        </div>
        
        <div v-else-if="orders.length === 0" class="empty-state">
          <p>暂无订单记录</p>
          <router-link to="/lottery-list" class="go-lottery">去抽奖赢取奖品</router-link>
        </div>
        
        <div v-else class="orders-list">
          <div 
            v-for="order in orders" 
            :key="order.id" 
            class="order-item"
          >
            <div class="order-header">
              <span class="order-no">订单号: {{ order.order_no }}</span>
              <span class="order-status" :class="order.status">
                {{ getStatusText(order.status) }}
              </span>
            </div>
            
            <div class="order-content">
              <div class="order-prize">
                <span class="prize-emoji">{{ order.prize_emoji || '🎁' }}</span>
                <span class="prize-name">{{ order.prize_name }}</span>
              </div>
              
              <div class="order-info">
                <div class="info-row">
                  <span class="info-label">收货人:</span>
                  <span class="info-value">{{ order.receiver_name }}</span>
                </div>
                <div class="info-row">
                  <span class="info-label">电话:</span>
                  <span class="info-value">{{ order.receiver_phone }}</span>
                </div>
                <div class="info-row">
                  <span class="info-label">地址:</span>
                  <span class="info-value">{{ order.province }} {{ order.city }} {{ order.district }} {{ order.address }}</span>
                </div>
                <div v-if="order.logistics_company || order.logistics_no" class="info-row">
                  <span class="info-label">物流:</span>
                  <span class="info-value">
                    {{ order.logistics_company || '' }} 
                    <span v-if="order.logistics_no">(单号: {{ order.logistics_no }})</span>
                  </span>
                </div>
              </div>
            </div>
            
            <div class="order-footer">
              <span class="order-time">{{ formatTime(order.created_at) }}</span>
              <button 
                v-if="order.status === 'shipped'" 
                class="confirm-btn"
                @click="confirmReceipt(order)"
              >
                确认收货
              </button>
            </div>
          </div>
        </div>
        
        <div v-if="hasMore" class="load-more">
          <button 
            @click="loadMore" 
            :disabled="isLoadingMore"
            class="load-button"
          >
            {{ isLoadingMore ? '加载中...' : '加载更多' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { PrizeExchangeOrder, PrizeExchangeStatus } from '../types'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const tabs = [
  { label: '全部', value: null as PrizeExchangeStatus | null },
  { label: '待发货', value: 'pending' as PrizeExchangeStatus },
  { label: '已发货', value: 'shipped' as PrizeExchangeStatus },
  { label: '已收货', value: 'received' as PrizeExchangeStatus },
]

const currentTab = ref<PrizeExchangeStatus | null>(null)
const orders = ref<PrizeExchangeOrder[]>([])
const isLoading = ref(false)
const isLoadingMore = ref(false)
const currentPage = ref(1)
const hasMore = ref(true)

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

const getStatusText = (status: PrizeExchangeStatus): string => {
  const statusMap: Record<PrizeExchangeStatus, string> = {
    pending: '待发货',
    shipped: '已发货',
    received: '已收货'
  }
  return statusMap[status] || status
}

const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

const fetchOrders = async (page: number = 1, append: boolean = false) => {
  if (page === 1) {
    isLoading.value = true
  } else {
    isLoadingMore.value = true
  }
  
  try {
    const params: Record<string, any> = { page, page_size: 20 }
    if (currentTab.value) {
      params.status = currentTab.value
    }
    
    const response = await api.get('/prize-exchange/my-orders', { params })
    
    if (response.data.success) {
      const data = response.data.data
      if (append) {
        orders.value = [...orders.value, ...data.data]
      } else {
        orders.value = data.data
      }
      hasMore.value = data.data.length === 20
      currentPage.value = page
    }
  } catch (err) {
    console.error('Failed to fetch orders:', err)
  } finally {
    isLoading.value = false
    isLoadingMore.value = false
  }
}

const switchTab = (value: PrizeExchangeStatus | null) => {
  currentTab.value = value
  currentPage.value = 1
  hasMore.value = true
  fetchOrders(1, false)
}

const loadMore = () => {
  fetchOrders(currentPage.value + 1, true)
}

const confirmReceipt = async (order: PrizeExchangeOrder) => {
  if (!confirm('确认已收到货物吗？')) return
  
  try {
    const response = await api.post(`/prize-exchange/${order.id}/confirm-receipt`)
    if (response.data.success) {
      alert('确认收货成功！')
      fetchOrders(1, false)
    }
  } catch (err: any) {
    console.error('Failed to confirm receipt:', err)
    alert(err.response?.data?.detail || '确认收货失败，请重试')
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

onMounted(() => {
  fetchOrders(1, false)
})
</script>

<style scoped>
.orders-container {
  position: relative;
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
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

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 30px;
  background: rgba(26, 26, 46, 0.9);
  border-bottom: 2px solid rgba(255, 215, 0, 0.3);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  font-size: 1.5rem;
  color: #ffd700;
  margin: 0;
  letter-spacing: 1px;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.nav-link {
  color: #e0e0e0;
  text-decoration: none;
  padding: 8px 15px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

.logout-button {
  padding: 8px 20px;
  background: transparent;
  color: #ff6b6b;
  border: 1px solid rgba(255, 107, 107, 0.5);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.logout-button:hover {
  background: rgba(255, 107, 107, 0.1);
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px 20px;
}

.orders-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 600px;
}

.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-wrap: wrap;
}

.tab-btn {
  padding: 8px 20px;
  background: transparent;
  color: #a0a0a0;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.tab-btn:hover {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
}

.tab-btn.active {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border-color: transparent;
}

.loading-state {
  text-align: center;
  padding: 40px;
  color: #a0a0a0;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #a0a0a0;
}

.empty-state p {
  margin-bottom: 20px;
}

.go-lottery {
  display: inline-block;
  padding: 10px 30px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  text-decoration: none;
  border-radius: 25px;
  font-weight: bold;
  transition: all 0.3s ease;
}

.go-lottery:hover {
  transform: scale(1.05);
}

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.order-item {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.order-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.order-no {
  color: #a0a0a0;
  font-size: 0.85rem;
  font-family: monospace;
}

.order-status {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 500;
}

.order-status.pending {
  background: rgba(255, 193, 7, 0.2);
  color: #ffc107;
}

.order-status.shipped {
  background: rgba(59, 130, 246, 0.2);
  color: #60a5fa;
}

.order-status.received {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.order-content {
  padding: 15px;
}

.order-prize {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.prize-emoji {
  font-size: 2rem;
}

.prize-name {
  color: #fff;
  font-size: 1.1rem;
  font-weight: 500;
}

.order-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-row {
  display: flex;
  gap: 8px;
}

.info-label {
  color: #a0a0a0;
  font-size: 0.9rem;
  min-width: 60px;
}

.info-value {
  color: #e0e0e0;
  font-size: 0.9rem;
  flex: 1;
  word-break: break-all;
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 15px;
  background: rgba(255, 255, 255, 0.02);
}

.order-time {
  color: #666;
  font-size: 0.85rem;
}

.confirm-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.confirm-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(34, 197, 94, 0.4);
}

.load-more {
  text-align: center;
  margin-top: 20px;
}

.load-button {
  padding: 12px 40px;
  background: transparent;
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.5);
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.95rem;
}

.load-button:hover:not(:disabled) {
  background: rgba(255, 215, 0, 0.1);
}

.load-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 15px;
    padding: 15px 20px;
  }
  
  .nav-right {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .logo {
    font-size: 1.2rem;
  }
  
  .orders-card {
    padding: 20px;
  }
  
  .tabs {
    justify-content: center;
  }
}
</style>
