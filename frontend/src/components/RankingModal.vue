<template>
  <div v-if="visible" class="ranking-modal-overlay" @click.self="handleClose">
    <div class="ranking-modal">
      <div class="ranking-header">
        <h2 class="ranking-title">🏆 排行榜</h2>
        <button class="close-btn" @click="handleClose">×</button>
      </div>
      
      <div class="ranking-tabs">
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'overall' }"
          @click="activeTab = 'overall'"
        >
          综合排行
        </button>
        <button 
          v-for="lt in lotteryTypes" 
          :key="lt.id"
          class="tab-btn" 
          :class="{ active: activeTab === lt.id }"
          @click="activeTab = lt.id"
        >
          {{ lt.name }}
        </button>
      </div>
      
      <div class="ranking-content">
        <div v-if="activeTab === 'overall'" class="overall-ranking">
          <div class="ranking-section">
            <h3 class="section-title">🎯 抽奖次数排行</h3>
            <div class="ranking-list">
              <div v-if="countRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in countRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="username">{{ item.username }}</span>
                </div>
                <span class="rank-value">
                  {{ item.total_count?.toLocaleString() }} 次
                </span>
              </div>
            </div>
          </div>
          
          <div class="ranking-section">
            <h3 class="section-title">💎 中奖金额排行</h3>
            <div class="ranking-list">
              <div v-if="valueRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in valueRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="username">{{ item.username }}</span>
                </div>
                <span class="rank-value">
                  💎 {{ item.total_value?.toLocaleString() }}
                </span>
              </div>
            </div>
          </div>
        </div>
        
        <div v-else class="type-ranking">
          <div class="ranking-section">
            <h3 class="section-title">🎯 抽奖次数排行</h3>
            <div class="ranking-list">
              <div v-if="typeCountRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in typeCountRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="username">{{ item.username }}</span>
                </div>
                <span class="rank-value">
                  {{ item.total_count?.toLocaleString() }} 次
                </span>
              </div>
            </div>
          </div>
          
          <div class="ranking-section">
            <h3 class="section-title">💎 中奖金额排行</h3>
            <div class="ranking-list">
              <div v-if="typeValueRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in typeValueRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="username">{{ item.username }}</span>
                </div>
                <span class="rank-value">
                  💎 {{ item.total_value?.toLocaleString() }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="ranking-footer">
        <span class="update-time">数据每小时更新一次</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import api from '../api'
import { RankingUser, RankingSummaryResponse, LotteryCountRankingResponse, PrizeValueRankingResponse } from '../types'

interface Props {
  visible: boolean
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
}>()

const activeTab = ref<string | number>('overall')
const lotteryTypes = ref<{ id: number; name: string }[]>([])
const countRanking = ref<RankingUser[]>([])
const valueRanking = ref<RankingUser[]>([])
const typeCountRanking = ref<RankingUser[]>([])
const typeValueRanking = ref<RankingUser[]>([])

const getRankIcon = (index: number) => {
  if (index === 0) return '🥇'
  if (index === 1) return '🥈'
  if (index === 2) return '🥉'
  return index + 1
}

const getRankClass = (index: number) => {
  if (index === 0) return 'gold'
  if (index === 1) return 'silver'
  if (index === 2) return 'bronze'
  return ''
}

const handleClose = () => {
  emit('update:visible', false)
}

const fetchSummary = async () => {
  try {
    const response = await api.get<RankingSummaryResponse>('/ranking/summary', {
      params: { days: 7, limit: 20 }
    })
    if (response.data.success) {
      lotteryTypes.value = response.data.data.lottery_types
      countRanking.value = response.data.data.count_ranking
      valueRanking.value = response.data.data.value_ranking
    }
  } catch (err) {
    console.error('Failed to fetch ranking summary:', err)
  }
}

const fetchTypeRanking = async (typeId: number) => {
  try {
    const [countResponse, valueResponse] = await Promise.all([
      api.get<LotteryCountRankingResponse>('/ranking/lottery-count', {
        params: { lottery_type_id: typeId, days: 7, limit: 20 }
      }),
      api.get<PrizeValueRankingResponse>('/ranking/prize-value', {
        params: { lottery_type_id: typeId, days: 7, limit: 20 }
      })
    ])
    
    if (countResponse.data.success) {
      typeCountRanking.value = countResponse.data.data.list
    }
    if (valueResponse.data.success) {
      typeValueRanking.value = valueResponse.data.data.list
    }
  } catch (err) {
    console.error('Failed to fetch type ranking:', err)
  }
}

watch(
  () => props.visible,
  (newVisible) => {
    if (newVisible) {
      fetchSummary()
      activeTab.value = 'overall'
    }
  }
)

watch(activeTab, (newTab) => {
  if (typeof newTab === 'number') {
    fetchTypeRanking(newTab)
  }
})
</script>

<style scoped>
.ranking-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.ranking-modal {
  width: 90%;
  max-width: 700px;
  max-height: 80vh;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    transform: translateY(30px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.ranking-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid rgba(255, 215, 0, 0.15);
}

.ranking-title {
  margin: 0;
  font-size: 1.5rem;
  color: #ffd700;
  text-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
}

.close-btn {
  width: 35px;
  height: 35px;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 1.5rem;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(255, 107, 107, 0.3);
  color: #ff6b6b;
}

.ranking-tabs {
  display: flex;
  gap: 5px;
  padding: 15px 20px;
  background: rgba(0, 0, 0, 0.2);
  overflow-x: auto;
  border-bottom: 1px solid rgba(255, 215, 0, 0.1);
}

.ranking-tabs::-webkit-scrollbar {
  height: 4px;
}

.ranking-tabs::-webkit-scrollbar-thumb {
  background: rgba(255, 215, 0, 0.3);
  border-radius: 2px;
}

.tab-btn {
  flex-shrink: 0;
  padding: 10px 20px;
  border: none;
  background: rgba(255, 255, 255, 0.05);
  color: #a0a0a0;
  font-size: 0.95rem;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.tab-btn:hover {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
}

.tab-btn.active {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  font-weight: 600;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.4);
}

.ranking-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.ranking-content::-webkit-scrollbar {
  width: 6px;
}

.ranking-content::-webkit-scrollbar-thumb {
  background: rgba(255, 215, 0, 0.3);
  border-radius: 3px;
}

.overall-ranking,
.type-ranking {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.ranking-section {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 15px;
  border: 1px solid rgba(255, 215, 0, 0.1);
}

.section-title {
  margin: 0 0 15px 0;
  font-size: 1.1rem;
  color: #fff;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(255, 215, 0, 0.1);
}

.ranking-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 10px;
  transition: all 0.3s ease;
}

.ranking-item:hover {
  background: rgba(255, 215, 0, 0.05);
}

.ranking-item.gold {
  background: linear-gradient(90deg, rgba(255, 215, 0, 0.15) 0%, transparent 100%);
  border-left: 3px solid #ffd700;
}

.ranking-item.silver {
  background: linear-gradient(90deg, rgba(192, 192, 192, 0.15) 0%, transparent 100%);
  border-left: 3px solid #c0c0c0;
}

.ranking-item.bronze {
  background: linear-gradient(90deg, rgba(205, 127, 50, 0.15) 0%, transparent 100%);
  border-left: 3px solid #cd7f32;
}

.rank-number {
  width: 40px;
  height: 40px;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 1.2rem;
  font-weight: bold;
  color: #a0a0a0;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 50%;
}

.rank-number.gold {
  background: radial-gradient(circle at 30% 30%, #fff7cc 0%, #ffd700 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
}

.rank-number.silver {
  background: radial-gradient(circle at 30% 30%, #f5f5f5 0%, #c0c0c0 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(192, 192, 192, 0.5);
}

.rank-number.bronze {
  background: radial-gradient(circle at 30% 30%, #deb887 0%, #cd7f32 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(205, 127, 50, 0.5);
}

.user-info {
  flex: 1;
}

.username {
  font-size: 0.95rem;
  color: #fff;
  font-weight: 500;
}

.rank-value {
  font-size: 0.95rem;
  font-weight: 600;
  color: #ffd700;
}

.empty-ranking {
  text-align: center;
  padding: 30px;
  color: #666;
  font-size: 0.95rem;
}

.ranking-footer {
  padding: 15px 25px;
  border-top: 1px solid rgba(255, 215, 0, 0.1);
  text-align: center;
}

.update-time {
  font-size: 0.85rem;
  color: #666;
}

@media (max-width: 600px) {
  .ranking-modal {
    width: 95%;
    max-height: 90vh;
  }
  
  .ranking-header {
    padding: 15px 20px;
  }
  
  .ranking-title {
    font-size: 1.3rem;
  }
  
  .ranking-content {
    padding: 15px;
  }
  
  .ranking-tabs {
    padding: 10px 15px;
  }
  
  .tab-btn {
    padding: 8px 15px;
    font-size: 0.9rem;
  }
}
</style>
