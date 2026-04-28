<template>
  <div class="lottery-history">
    <div class="container">
      <h1 class="page-title">我的抽奖记录</h1>
      
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>
      
      <div v-else-if="records.length === 0" class="empty-state">
        <div class="empty-icon">🎰</div>
        <h3>暂无抽奖记录</h3>
        <p>快去抽奖试试手气吧！</p>
        <router-link to="/lottery-list" class="btn-primary">
          前往抽奖
        </router-link>
      </div>
      
      <div v-else>
        <div class="stats-card">
          <div class="stat-item">
            <span class="stat-value">{{ total }}</span>
            <span class="stat-label">总抽奖次数</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ totalSpent }}</span>
            <span class="stat-label">消耗钻石</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ totalEarned }}</span>
            <span class="stat-label">获得钻石</span>
          </div>
        </div>
        
        <div class="records-list">
          <div 
            v-for="record in records" 
            :key="record.id" 
            class="record-card"
          >
            <div class="record-header">
              <div class="prize-info">
                <span class="prize-emoji">{{ record.prize_emoji || '🎁' }}</span>
                <div class="prize-details">
                  <span class="prize-name">{{ record.prize_name }}</span>
                  <span class="lottery-type">{{ record.lottery_type_name || '抽奖' }}</span>
                </div>
              </div>
              <div class="record-time">
                {{ formatTime(record.created_at) }}
              </div>
            </div>
            
            <div class="record-footer">
              <div class="diamond-info">
                <span v-if="record.diamonds_spent > 0" class="spent">
                  消耗: <strong>-{{ record.diamonds_spent }}</strong> 💎
                </span>
                <span v-if="record.diamonds_earned > 0" class="earned">
                  获得: <strong>+{{ record.diamonds_earned }}</strong> 💎
                </span>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="hasMore" class="load-more-container">
          <button 
            @click="loadMore" 
            :disabled="loadingMore"
            class="btn-load-more"
          >
            <span v-if="loadingMore">加载中...</span>
            <span v-else>加载更多</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import type { LotteryRecord } from '../types'

const loading = ref(true)
const loadingMore = ref(false)
const records = ref<LotteryRecord[]>([])
const page = ref(1)
const pageSize = 20
const total = ref(0)

const hasMore = computed(() => records.value.length < total.value)

const totalSpent = computed(() => 
  records.value.reduce((sum, r) => sum + (r.diamonds_spent || 0), 0)
)

const totalEarned = computed(() => 
  records.value.reduce((sum, r) => sum + (r.diamonds_earned || 0), 0)
)

const formatTime = (timeStr: string): string => {
  const date = new Date(timeStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

const loadRecords = async (isLoadMore = false) => {
  if (isLoadMore) {
    loadingMore.value = true
  } else {
    loading.value = true
    page.value = 1
    records.value = []
  }
  
  try {
    const response = await api.get('/lottery/history', {
      params: {
        page: page.value,
        page_size: pageSize
      }
    })
    
    const data = response.data
    total.value = data.total
    
    if (isLoadMore) {
      records.value = [...records.value, ...data.data]
    } else {
      records.value = data.data
    }
  } catch (error) {
    console.error('加载抽奖记录失败:', error)
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  page.value++
  loadRecords(true)
}

onMounted(() => {
  loadRecords()
})
</script>

<style scoped>
.lottery-history {
  min-height: 100vh;
  padding: 20px;
  background: linear-gradient(180deg, #1a1a2e 0%, #0f0f1a 100%);
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  font-size: 1.8rem;
  color: #ffd700;
  text-align: center;
  margin-bottom: 30px;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #a0a0a0;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(255, 215, 0, 0.3);
  border-top-color: #ffd700;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 15px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 5rem;
  margin-bottom: 20px;
}

.empty-state h3 {
  color: #fff;
  font-size: 1.3rem;
  margin-bottom: 10px;
}

.empty-state p {
  color: #a0a0a0;
  margin-bottom: 25px;
}

.btn-primary {
  display: inline-block;
  padding: 12px 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 25px;
  font-weight: 600;
  transition: transform 0.2s, box-shadow 0.2s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
}

.stats-card {
  display: flex;
  justify-content: space-around;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 25px;
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #ffd700;
  text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
}

.stat-label {
  font-size: 0.9rem;
  color: #a0a0a0;
  margin-top: 5px;
}

.records-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.record-card {
  background: linear-gradient(135deg, rgba(45, 27, 78, 0.8) 0%, rgba(26, 26, 46, 0.8) 100%);
  border-radius: 12px;
  padding: 18px;
  border: 1px solid rgba(255, 215, 0, 0.2);
  transition: transform 0.2s, box-shadow 0.2s;
}

.record-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.4);
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.prize-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.prize-emoji {
  font-size: 2.5rem;
}

.prize-details {
  display: flex;
  flex-direction: column;
}

.prize-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #fff;
  margin-bottom: 3px;
}

.lottery-type {
  font-size: 0.85rem;
  color: #667eea;
  background: rgba(102, 126, 234, 0.2);
  padding: 2px 10px;
  border-radius: 10px;
  display: inline-block;
  width: fit-content;
}

.record-time {
  font-size: 0.85rem;
  color: #888;
}

.record-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.diamond-info {
  display: flex;
  gap: 20px;
}

.spent {
  color: #ff6b6b;
  font-size: 0.9rem;
}

.earned {
  color: #51cf66;
  font-size: 0.9rem;
}

.load-more-container {
  text-align: center;
  margin-top: 30px;
}

.btn-load-more {
  padding: 12px 40px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
  color: #667eea;
  border: 1px solid rgba(102, 126, 234, 0.5);
  border-radius: 25px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-load-more:hover:not(:disabled) {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.5) 0%, rgba(118, 75, 162, 0.5) 100%);
  transform: translateY(-2px);
}

.btn-load-more:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .stats-card {
    flex-direction: column;
    gap: 20px;
  }
  
  .record-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .record-time {
    align-self: flex-end;
  }
  
  .diamond-info {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
