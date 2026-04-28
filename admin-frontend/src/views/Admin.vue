<template>
  <div class="admin-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">⚙️ 后台管理</h1>
      </div>
      <div class="nav-right">
        <span class="user-info">
          👤 {{ userStore.user?.username }}
          <span class="admin-badge">管理员</span>
        </span>
        <button @click="handleLogout" class="logout-button">退出</button>
      </div>
    </nav>
    
    <div class="sidebar">
      <div class="menu-item" :class="{ active: activeTab === 'stats' }" @click="activeTab = 'stats'">
        <span class="menu-icon">📊</span>
        <span>数据统计</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'users' }" @click="activeTab = 'users'">
        <span class="menu-icon">👥</span>
        <span>用户管理</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'prizes' }" @click="activeTab = 'prizes'">
        <span class="menu-icon">🎁</span>
        <span>奖品管理</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'records' }" @click="activeTab = 'records'">
        <span class="menu-icon">📋</span>
        <span>抽奖记录</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'lottery-types' }" @click="activeTab = 'lottery-types'">
        <span class="menu-icon">🎰</span>
        <span>抽奖类型</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'configs' }" @click="activeTab = 'configs'">
        <span class="menu-icon">⚙️</span>
        <span>系统配置</span>
      </div>
    </div>
    
    <div class="main-content">
      <div v-if="activeTab === 'stats'" class="tab-content">
        <h2 class="tab-title">📊 数据统计</h2>
        
        <div class="stats-cards">
          <div class="stat-card">
            <div class="stat-icon">👥</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.total_users }}</span>
              <span class="stat-label">总用户数</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🎰</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.total_spins }}</span>
              <span class="stat-label">总抽奖次数</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">💎</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.total_diamonds_spent.toLocaleString() }}</span>
              <span class="stat-label">消耗钻石</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🎁</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.total_diamonds_earned.toLocaleString() }}</span>
              <span class="stat-label">发放钻石</span>
            </div>
          </div>
        </div>
        
        <div class="prize-distribution" v-if="stats.prize_distribution?.length > 0">
          <h3 class="section-title">奖品中奖分布</h3>
          <div class="distribution-list">
            <div 
              v-for="item in stats.prize_distribution" 
              :key="item.prize_name" 
              class="distribution-item"
            >
              <span class="prize-name">{{ item.prize_name }}</span>
              <div class="progress-bar">
                <div 
                  class="progress-fill" 
                  :style="{ width: getPercentage(item.count, stats.total_spins) + '%' }"
                ></div>
              </div>
              <span class="count">{{ item.count }}次</span>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="activeTab === 'users'" class="tab-content">
        <h2 class="tab-title">👥 用户管理</h2>
        
        <div class="search-bar">
          <input 
            v-model="userSearch" 
            type="text" 
            class="search-input" 
            placeholder="搜索用户名或手机号..."
            @input="searchUsers"
          />
          <select v-model="userActiveFilter" class="filter-select" @change="searchUsers">
            <option value="">全部</option>
            <option :value="true">正常</option>
            <option :value="false">禁用</option>
          </select>
        </div>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>用户名</th>
                <th>手机号</th>
                <th>钻石</th>
                <th>状态</th>
                <th>管理员</th>
                <th>注册时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id">
                <td>{{ user.id }}</td>
                <td>{{ user.username }}</td>
                <td>{{ user.phone }}</td>
                <td>
                  <input 
                    v-if="editingUserId === user.id"
                    type="number" 
                    v-model="editDiamondsValue"
                    class="points-input"
                  />
                  <span v-else class="points-value">{{ user.diamonds.toLocaleString() }}</span>
                </td>
                <td>
                  <span class="status-badge" :class="user.is_active ? 'active' : 'inactive'">
                    {{ user.is_active ? '正常' : '禁用' }}
                  </span>
                </td>
                <td>
                  <span class="admin-badge" :class="user.is_admin ? 'yes' : 'no'">
                    {{ user.is_admin ? '是' : '否' }}
                  </span>
                </td>
                <td>{{ formatTime(user.created_at) }}</td>
                <td>
                  <div class="action-buttons">
                    <button 
                      v-if="editingUserId === user.id"
                      class="action-btn save"
                      @click="saveUserPoints(user.id)"
                    >
                      保存
                    </button>
                    <button 
                      v-else
                      class="action-btn edit"
                      @click="startEditDiamonds(user)"
                    >
                      编辑钻石
                    </button>
                    <button 
                      class="action-btn toggle"
                      @click="toggleUserStatus(user)"
                    >
                      {{ user.is_active ? '禁用' : '启用' }}
                    </button>
                    <button 
                      v-if="user.id !== userStore.user?.id"
                      class="action-btn admin-toggle"
                      @click="toggleUserAdmin(user)"
                    >
                      {{ user.is_admin ? '取消管理员' : '设为管理员' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="users.length === 0" class="empty-state">
          暂无用户数据
        </div>
        
        <div class="pagination">
          <button 
            @click="prevUserPage" 
            :disabled="userPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">第 {{ userPage }} 页</span>
          <button 
            @click="nextUserPage"
            :disabled="users.length < userPageSize"
            class="page-btn"
          >
            下一页
          </button>
        </div>
      </div>
      
      <div v-if="activeTab === 'prizes'" class="tab-content">
        <div class="tab-header">
          <h2 class="tab-title">🎁 奖品管理</h2>
          <button class="add-btn" @click="showAddPrizeModal = true">
            + 添加奖品
          </button>
        </div>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>图标</th>
                <th>名称</th>
                <th>钻石价值</th>
                <th>概率</th>
                <th>排序</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="prize in prizes" :key="prize.id">
                <td>{{ prize.id }}</td>
                <td><span class="prize-emoji">{{ prize.emoji }}</span></td>
                <td>{{ prize.name }}</td>
                <td>
                  <span class="diamond-value" :class="{ 'jackpot': prize.value >= 10000 }">
                    💎 {{ prize.value.toLocaleString() }}
                  </span>
                </td>
                <td>{{ (prize.probability * 100).toFixed(1) }}%</td>
                <td>{{ prize.sort_order }}</td>
                <td>
                  <span class="status-badge" :class="prize.is_active ? 'active' : 'inactive'">
                    {{ prize.is_active ? '启用' : '禁用' }}
                  </span>
                </td>
                <td>
                  <div class="action-buttons">
                    <button 
                      class="action-btn edit"
                      @click="startEditPrize(prize)"
                    >
                      编辑
                    </button>
                    <button 
                      class="action-btn toggle"
                      @click="togglePrizeStatus(prize)"
                    >
                      {{ prize.is_active ? '禁用' : '启用' }}
                    </button>
                    <button 
                      class="action-btn delete"
                      @click="confirmDeletePrize(prize)"
                    >
                      删除
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="prizes.length === 0" class="empty-state">
          暂无奖品数据
        </div>
      </div>
      
      <div v-if="activeTab === 'records'" class="tab-content">
        <h2 class="tab-title">📋 抽奖记录</h2>
        
        <div class="search-bar">
          <input 
            v-model="recordUserSearch" 
            type="number" 
            class="search-input" 
            placeholder="用户ID..."
          />
          <button class="search-btn" @click="searchRecords">搜索</button>
        </div>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>用户ID</th>
                <th>奖品</th>
                <th>消耗钻石</th>
                <th>获得钻石</th>
                <th>抽奖时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="record in records" :key="record.id">
                <td>{{ record.id }}</td>
                <td>{{ record.user_id }}</td>
                <td>{{ record.prize_name }}</td>
                <td>{{ record.diamonds_spent.toLocaleString() }}</td>
                <td>{{ record.diamonds_earned.toLocaleString() }}</td>
                <td>{{ formatTime(record.created_at) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="records.length === 0" class="empty-state">
          暂无抽奖记录
        </div>
        
        <div class="pagination">
          <button 
            @click="prevRecordPage" 
            :disabled="recordPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">第 {{ recordPage }} 页</span>
          <button 
            @click="nextRecordPage"
            :disabled="records.length < recordPageSize"
            class="page-btn"
          >
            下一页
          </button>
        </div>
      </div>
      
      <div v-if="activeTab === 'lottery-types'" class="tab-content">
        <div class="tab-header">
          <h2 class="tab-title">🎰 抽奖类型</h2>
          <button class="add-btn" @click="showAddLotteryTypeModal = true">
            + 添加类型
          </button>
        </div>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>名称</th>
                <th>类型代码</th>
                <th>描述</th>
                <th>每次消耗</th>
                <th>排序</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="type in lotteryTypes" :key="type.id">
                <td>{{ type.id }}</td>
                <td>{{ type.name }}</td>
                <td><code class="type-code">{{ type.type_code }}</code></td>
                <td>{{ type.description || '-' }}</td>
                <td>💎 {{ type.cost_per_spin.toLocaleString() }}</td>
                <td>{{ type.sort_order }}</td>
                <td>
                  <span class="status-badge" :class="type.is_active ? 'active' : 'inactive'">
                    {{ type.is_active ? '启用' : '禁用' }}
                  </span>
                </td>
                <td>
                  <div class="action-buttons">
                    <button 
                      class="action-btn edit"
                      @click="startEditLotteryType(type)"
                    >
                      编辑
                    </button>
                    <button 
                      class="action-btn toggle"
                      @click="toggleLotteryTypeStatus(type)"
                    >
                      {{ type.is_active ? '禁用' : '启用' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="lotteryTypes.length === 0" class="empty-state">
          暂无抽奖类型数据
        </div>
      </div>
      
      <div v-if="activeTab === 'configs'" class="tab-content">
        <h2 class="tab-title">⚙️ 系统配置</h2>
        
        <div class="table-container">
          <table class="data-table configs-table">
            <thead>
              <tr>
                <th>配置Key</th>
                <th>配置值</th>
                <th>类型</th>
                <th>说明</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="config in configs" :key="config.id">
                <td class="config-key">
                  {{ config.config_key }}
                </td>
                <td>
                  <template v-if="editingConfigId === config.id">
                    <input 
                      v-if="config.config_type === 'boolean'"
                      type="checkbox" 
                      v-model="editingConfigValue"
                      true-value="true"
                      false-value="false"
                      class="config-checkbox"
                    />
                    <input 
                      v-else
                      :type="config.config_type === 'integer' || config.config_type === 'float' ? 'number' : 'text'"
                      v-model="editingConfigValue"
                      class="config-input"
                      :placeholder="config.description || ''"
                    />
                  </template>
                  <template v-else>
                    <span 
                      :class="{ 
                        'config-value-highlight': config.config_key === 'lottery.jackpot_threshold' 
                      }"
                    >
                      {{ getConfigDisplay(config) }}
                    </span>
                    <template v-if="config.config_key === 'lottery.jackpot_threshold'">
                      <span class="config-unit"> 💎</span>
                    </template>
                  </template>
                </td>
                <td>
                  <span class="config-type-badge" :class="config.config_type">
                    {{ config.config_type }}
                  </span>
                </td>
                <td>
                  <span class="config-description">
                    {{ config.description || '-' }}
                  </span>
                </td>
                <td>
                  <div class="action-buttons">
                    <template v-if="editingConfigId === config.id">
                      <button 
                        class="action-btn save" 
                        @click="saveConfig(config)"
                      >
                        保存
                      </button>
                      <button 
                        class="action-btn cancel" 
                        @click="cancelEditConfig"
                      >
                        取消
                      </button>
                    </template>
                    <template v-else>
                      <button 
                        class="action-btn edit" 
                        :disabled="!config.is_editable"
                        :class="{ disabled: !config.is_editable }"
                        @click="startEditConfig(config)"
                      >
                        {{ config.is_editable ? '编辑' : '只读' }}
                      </button>
                    </template>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="configs.length === 0" class="empty-state">
          暂无配置数据
        </div>
      </div>
    </div>
    
    <div v-if="showAddPrizeModal || showEditPrizeModal" class="modal-overlay">
      <div class="modal-content">
        <h3 class="modal-title">
          {{ showAddPrizeModal ? '添加奖品' : '编辑奖品' }}
        </h3>
        
        <form @submit.prevent="savePrize" class="prize-form">
          <div class="form-group">
            <label class="form-label">奖品名称</label>
            <input 
              v-model="prizeForm.name"
              type="text" 
              class="form-input" 
              placeholder="请输入奖品名称"
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">图标 (emoji)</label>
            <input 
              v-model="prizeForm.emoji"
              type="text" 
              class="form-input" 
              placeholder="例如: 📱"
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">中奖概率 (0-1)</label>
            <input 
              v-model.number="prizeForm.probability"
              type="number" 
              class="form-input" 
              step="0.01"
              min="0"
              max="1"
              placeholder="例如: 0.1 表示10%"
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">排序值 (越小越靠前)</label>
            <input 
              v-model.number="prizeForm.sort_order"
              type="number" 
              class="form-input" 
              placeholder="例如: 1"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">钻石价值 (达到阈值视为大奖)</label>
            <input 
              v-model.number="prizeForm.value"
              type="number" 
              class="form-input" 
              placeholder="例如: 10000"
            />
            <p class="form-hint">钻石价值大于等于大奖阈值的奖品会被视为大奖，触发飘屏提示</p>
          </div>
          
          <div class="form-group">
            <label class="checkbox-label">
              <input 
                v-model="prizeForm.is_active"
                type="checkbox"
              />
              启用
            </label>
          </div>
          
          <div class="modal-actions">
            <button type="button" class="cancel-btn" @click="closePrizeModal">
              取消
            </button>
            <button type="submit" class="submit-btn">
              保存
            </button>
          </div>
        </form>
      </div>
    </div>
    
    <div v-if="showAddLotteryTypeModal || showEditLotteryTypeModal" class="modal-overlay">
      <div class="modal-content">
        <h3 class="modal-title">
          {{ showAddLotteryTypeModal ? '添加抽奖类型' : '编辑抽奖类型' }}
        </h3>
        
        <form @submit.prevent="saveLotteryType" class="prize-form">
          <div class="form-group">
            <label class="form-label">类型名称</label>
            <input 
              v-model="lotteryTypeForm.name"
              type="text" 
              class="form-input" 
              placeholder="例如: 幸运圆盘"
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">类型代码</label>
            <input 
              v-model="lotteryTypeForm.type_code"
              type="text" 
              class="form-input" 
              placeholder="例如: wheel 或 grid"
              required
              :disabled="showEditLotteryTypeModal"
            />
            <p class="form-hint">wheel = 圆盘抽奖, grid = 九宫格抽奖</p>
          </div>
          
          <div class="form-group">
            <label class="form-label">描述</label>
            <input 
              v-model="lotteryTypeForm.description"
              type="text" 
              class="form-input" 
              placeholder="例如: 经典圆盘抽奖"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">每次抽奖消耗钻石</label>
            <input 
              v-model.number="lotteryTypeForm.cost_per_spin"
              type="number" 
              class="form-input" 
              placeholder="例如: 1000"
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">排序值</label>
            <input 
              v-model.number="lotteryTypeForm.sort_order"
              type="number" 
              class="form-input" 
              placeholder="例如: 0"
            />
          </div>
          
          <div class="form-group">
            <label class="checkbox-label">
              <input 
                v-model="lotteryTypeForm.is_active"
                type="checkbox"
              />
              启用
            </label>
          </div>
          
          <div class="modal-actions">
            <button type="button" class="cancel-btn" @click="closeLotteryTypeModal">
              取消
            </button>
            <button type="submit" class="submit-btn">
              保存
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { User, Prize, LotteryRecord, LotteryStats, SystemConfig, LotteryType, PaginatedResponse } from '../types'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref<'stats' | 'users' | 'prizes' | 'records' | 'lottery-types' | 'configs'>('stats')

const stats = ref<LotteryStats>({
  total_spins: 0,
  total_users: 0,
  total_diamonds_spent: 0,
  total_diamonds_earned: 0,
  prize_distribution: []
})

const users = ref<User[]>([])
const userSearch = ref('')
const userActiveFilter = ref<boolean | ''>('')
const userPage = ref(1)
const userPageSize = 10
const editingUserId = ref<number | null>(null)
const editDiamondsValue = ref(0)

const prizes = ref<Prize[]>([])
const showAddPrizeModal = ref(false)
const showEditPrizeModal = ref(false)
const editingPrizeId = ref<number | null>(null)
const prizeForm = ref({
  name: '',
  emoji: '🎁',
  probability: 0.1,
  sort_order: 0,
  is_active: true,
  value: 0
})

const lotteryTypes = ref<LotteryType[]>([])
const showAddLotteryTypeModal = ref(false)
const showEditLotteryTypeModal = ref(false)
const editingLotteryTypeId = ref<number | null>(null)
const lotteryTypeForm = ref({
  name: '',
  type_code: '',
  description: '',
  cost_per_spin: 1000,
  sort_order: 0,
  is_active: true
})

const records = ref<LotteryRecord[]>([])
const recordUserSearch = ref('')
const recordPage = ref(1)
const recordPageSize = 10

const configs = ref<SystemConfig[]>([])
const editingConfigId = ref<number | null>(null)
const editingConfigValue = ref<any>('')
const configPage = ref(1)
const configPageSize = 20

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

const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

const getPercentage = (count: number, total: number) => {
  if (total === 0) return 0
  return (count / total) * 100
}

const fetchStats = async () => {
  try {
    const response = await api.get<LotteryStats>('/lottery/stats')
    stats.value = response.data
  } catch (err) {
    console.error('Failed to fetch stats:', err)
  }
}

const fetchUsers = async () => {
  try {
    const params: any = {
      page: userPage.value,
      page_size: userPageSize
    }
    if (userSearch.value) {
      params.search = userSearch.value
    }
    if (userActiveFilter.value !== '') {
      params.is_active = userActiveFilter.value
    }
    
    const response = await api.get<PaginatedResponse<User>>('/users/', { params })
    users.value = response.data.data
  } catch (err) {
    console.error('Failed to fetch users:', err)
  }
}

const searchUsers = () => {
  userPage.value = 1
  fetchUsers()
}

const prevUserPage = () => {
  if (userPage.value > 1) {
    userPage.value--
    fetchUsers()
  }
}

const nextUserPage = () => {
  userPage.value++
  fetchUsers()
}

const startEditDiamonds = (user: User) => {
  editingUserId.value = user.id
  editDiamondsValue.value = user.diamonds
}

const saveUserPoints = async (userId: number) => {
  try {
    await api.put(`/users/${userId}`, {
      diamonds: editDiamondsValue.value
    })
    editingUserId.value = null
    fetchUsers()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const toggleUserStatus = async (user: User) => {
  try {
    await api.put(`/users/${user.id}`, {
      is_active: !user.is_active
    })
    fetchUsers()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const toggleUserAdmin = async (user: User) => {
  try {
    await api.put(`/users/${user.id}`, {
      is_admin: !user.is_admin
    })
    fetchUsers()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const fetchPrizes = async () => {
  try {
    const response = await api.get<Prize[]>('/prizes/', {
      params: { include_inactive: true }
    })
    prizes.value = response.data
  } catch (err) {
    console.error('Failed to fetch prizes:', err)
  }
}

const startEditPrize = (prize: Prize) => {
  editingPrizeId.value = prize.id
  prizeForm.value = {
    name: prize.name,
    emoji: prize.emoji,
    probability: prize.probability,
    sort_order: prize.sort_order,
    is_active: prize.is_active,
    value: prize.value || 0
  }
  showEditPrizeModal.value = true
}

const closePrizeModal = () => {
  showAddPrizeModal.value = false
  showEditPrizeModal.value = false
  editingPrizeId.value = null
  prizeForm.value = {
    name: '',
    emoji: '🎁',
    probability: 0.1,
    sort_order: 0,
    is_active: true,
    value: 0
  }
}

const savePrize = async () => {
  try {
    if (showAddPrizeModal.value) {
      await api.post('/prizes/', prizeForm.value)
    } else if (editingPrizeId.value) {
      await api.put(`/prizes/${editingPrizeId.value}`, prizeForm.value)
    }
    closePrizeModal()
    fetchPrizes()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const togglePrizeStatus = async (prize: Prize) => {
  try {
    await api.put(`/prizes/${prize.id}`, {
      is_active: !prize.is_active
    })
    fetchPrizes()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const confirmDeletePrize = async (prize: Prize) => {
  if (confirm(`确定要删除奖品 "${prize.name}" 吗？`)) {
    try {
      await api.delete(`/prizes/${prize.id}`)
      fetchPrizes()
    } catch (err: any) {
      alert(err.response?.data?.detail || '删除失败')
    }
  }
}

const fetchLotteryTypes = async () => {
  try {
    const response = await api.get<LotteryType[]>('/lottery-types/all')
    lotteryTypes.value = response.data
  } catch (err) {
    console.error('Failed to fetch lottery types:', err)
  }
}

const startEditLotteryType = (type: LotteryType) => {
  editingLotteryTypeId.value = type.id
  lotteryTypeForm.value = {
    name: type.name,
    type_code: type.type_code,
    description: type.description || '',
    cost_per_spin: type.cost_per_spin,
    sort_order: type.sort_order,
    is_active: type.is_active
  }
  showEditLotteryTypeModal.value = true
}

const closeLotteryTypeModal = () => {
  showAddLotteryTypeModal.value = false
  showEditLotteryTypeModal.value = false
  editingLotteryTypeId.value = null
  lotteryTypeForm.value = {
    name: '',
    type_code: '',
    description: '',
    cost_per_spin: 1000,
    sort_order: 0,
    is_active: true
  }
}

const saveLotteryType = async () => {
  try {
    if (showAddLotteryTypeModal.value) {
      await api.post('/lottery-types/', lotteryTypeForm.value)
    } else if (editingLotteryTypeId.value) {
      await api.put(`/lottery-types/${editingLotteryTypeId.value}`, {
        name: lotteryTypeForm.value.name,
        description: lotteryTypeForm.value.description,
        cost_per_spin: lotteryTypeForm.value.cost_per_spin,
        sort_order: lotteryTypeForm.value.sort_order,
        is_active: lotteryTypeForm.value.is_active
      })
    }
    closeLotteryTypeModal()
    fetchLotteryTypes()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const toggleLotteryTypeStatus = async (type: LotteryType) => {
  try {
    await api.put(`/lottery-types/${type.id}`, {
      is_active: !type.is_active
    })
    fetchLotteryTypes()
  } catch (err: any) {
    alert(err.response?.data?.detail || '操作失败')
  }
}

const fetchRecords = async () => {
  try {
    const params: any = {
      page: recordPage.value,
      page_size: recordPageSize
    }
    if (recordUserSearch.value) {
      params.user_id = parseInt(recordUserSearch.value)
    }
    
    const response = await api.get<PaginatedResponse<LotteryRecord>>('/lottery/records', { params })
    records.value = response.data.data
  } catch (err) {
    console.error('Failed to fetch records:', err)
  }
}

const searchRecords = () => {
  recordPage.value = 1
  fetchRecords()
}

const prevRecordPage = () => {
  if (recordPage.value > 1) {
    recordPage.value--
    fetchRecords()
  }
}

const nextRecordPage = () => {
  recordPage.value++
  fetchRecords()
}

const fetchConfigs = async () => {
  try {
    const response = await api.get<PaginatedResponse<SystemConfig>>('/system/configs', {
      params: {
        page: configPage.value,
        page_size: configPageSize
      }
    })
    configs.value = response.data.data
  } catch (err) {
    console.error('Failed to fetch configs:', err)
  }
}

const startEditConfig = (config: SystemConfig) => {
  if (!config.is_editable) {
    alert('该配置不允许修改')
    return
  }
  editingConfigId.value = config.id
  
  if (config.config_type === 'boolean') {
    editingConfigValue.value = config.config_value === 'true'
  } else if (config.config_type === 'integer') {
    editingConfigValue.value = parseInt(config.config_value) || 0
  } else if (config.config_type === 'float') {
    editingConfigValue.value = parseFloat(config.config_value) || 0.0
  } else {
    editingConfigValue.value = config.config_value
  }
}

const saveConfig = async (config: SystemConfig) => {
  try {
    let valueToSave: string
    if (config.config_type === 'boolean') {
      valueToSave = editingConfigValue.value ? 'true' : 'false'
    } else {
      valueToSave = String(editingConfigValue.value)
    }
    
    await api.put(`/system/configs/${config.config_key}`, {
      config_value: valueToSave
    })
    editingConfigId.value = null
    fetchConfigs()
  } catch (err: any) {
    alert(err.response?.data?.detail || '保存失败')
  }
}

const cancelEditConfig = () => {
  editingConfigId.value = null
  editingConfigValue.value = ''
}

const getConfigDisplay = (config: SystemConfig) => {
  if (config.config_type === 'boolean') {
    return config.config_value === 'true' ? '是' : '否'
  }
  return config.config_value
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

watch(activeTab, (newTab) => {
  if (newTab === 'stats') fetchStats()
  if (newTab === 'users') fetchUsers()
  if (newTab === 'prizes') fetchPrizes()
  if (newTab === 'records') fetchRecords()
  if (newTab === 'lottery-types') fetchLotteryTypes()
  if (newTab === 'configs') fetchConfigs()
})

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.admin-container {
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

.user-info {
  color: #e0e0e0;
  font-size: 0.95rem;
}

.admin-badge {
  display: inline-block;
  padding: 2px 10px;
  margin-left: 8px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  background: rgba(168, 85, 247, 0.2);
  color: #a855f7;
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

.sidebar {
  position: fixed;
  left: 0;
  top: 60px;
  width: 180px;
  height: calc(100vh - 60px);
  background: rgba(26, 26, 46, 0.95);
  border-right: 2px solid rgba(255, 215, 0, 0.2);
  padding: 20px 0;
  z-index: 50;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 15px 25px;
  color: #a0a0a0;
  cursor: pointer;
  transition: all 0.3s ease;
}

.menu-item:hover {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
}

.menu-item.active {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
  border-left: 3px solid #ffd700;
}

.menu-icon {
  font-size: 1.2rem;
}

.main-content {
  margin-left: 180px;
  padding: 30px;
  flex: 1;
}

.tab-content {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  min-height: calc(100vh - 150px);
}

.tab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.tab-title {
  color: #ffd700;
  font-size: 1.5rem;
  margin: 0 0 20px 0;
}

.add-btn {
  padding: 10px 25px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  font-weight: bold;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.add-btn:hover {
  transform: scale(1.05);
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #ffd700;
}

.stat-label {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.prize-distribution {
  margin-top: 30px;
}

.section-title {
  color: #e0e0e0;
  font-size: 1.2rem;
  margin-bottom: 15px;
}

.distribution-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.distribution-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}

.distribution-item .prize-name {
  width: 150px;
  color: #e0e0e0;
  font-weight: 500;
}

.progress-bar {
  flex: 1;
  height: 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #ffd700, #ff8c00);
  border-radius: 10px;
  transition: width 0.3s ease;
}

.distribution-item .count {
  width: 80px;
  text-align: right;
  color: #a0a0a0;
}

.search-bar {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.search-input {
  flex: 1;
  min-width: 200px;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #ffd700;
}

.search-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.filter-select {
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  cursor: pointer;
  min-width: 100px;
}

.filter-select:focus {
  outline: none;
  border-color: #ffd700;
}

.filter-select option {
  background: #1a1a2e;
}

.search-btn {
  padding: 12px 30px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-weight: bold;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.search-btn:hover {
  transform: scale(1.05);
}

.table-container {
  overflow-x: auto;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 800px;
}

.data-table th,
.data-table td {
  padding: 12px 15px;
  text-align: left;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.data-table th {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
  font-weight: 600;
  font-size: 0.9rem;
}

.data-table td {
  color: #e0e0e0;
  font-size: 0.9rem;
}

.data-table tr:hover {
  background: rgba(255, 255, 255, 0.02);
}

.points-input {
  width: 80px;
  padding: 5px 10px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.5);
  border-radius: 5px;
  color: #fff;
  font-size: 0.9rem;
}

.points-value {
  color: #ffd700;
  font-weight: 500;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 500;
}

.status-badge.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.status-badge.inactive {
  background: rgba(255, 107, 107, 0.2);
  color: #ff6b6b;
}

.prize-emoji {
  font-size: 1.5rem;
}

.type-code {
  font-family: 'Consolas', 'Monaco', monospace;
  background: rgba(102, 126, 234, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
  color: #667eea;
  font-size: 0.85rem;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.action-btn {
  padding: 6px 12px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 500;
  transition: all 0.3s ease;
}

.action-btn.edit {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.action-btn.edit:hover {
  background: rgba(59, 130, 246, 0.3);
}

.action-btn.save {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.action-btn.save:hover {
  background: rgba(34, 197, 94, 0.3);
}

.action-btn.toggle {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
}

.action-btn.toggle:hover {
  background: rgba(255, 215, 0, 0.3);
}

.action-btn.admin-toggle {
  background: rgba(168, 85, 247, 0.2);
  color: #a855f7;
}

.action-btn.admin-toggle:hover {
  background: rgba(168, 85, 247, 0.3);
}

.action-btn.delete {
  background: rgba(255, 107, 107, 0.2);
  color: #ff6b6b;
}

.action-btn.delete:hover {
  background: rgba(255, 107, 107, 0.3);
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #a0a0a0;
  font-size: 1rem;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 15px;
  margin-top: 20px;
}

.page-btn {
  padding: 10px 25px;
  background: rgba(255, 255, 255, 0.05);
  color: #e0e0e0;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.page-btn:hover:not(:disabled) {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  padding: 40px;
  border-radius: 20px;
  width: 100%;
  max-width: 450px;
  border: 2px solid rgba(255, 215, 0, 0.3);
}

.modal-title {
  color: #ffd700;
  font-size: 1.5rem;
  margin: 0 0 25px 0;
  text-align: center;
}

.prize-form {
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
  font-size: 0.95rem;
  font-weight: 500;
}

.form-input {
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: #ffd700;
}

.form-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.form-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #e0e0e0;
  cursor: pointer;
}

.checkbox-label input[type="checkbox"] {
  width: 18px;
  height: 18px;
  accent-color: #ffd700;
}

.form-hint {
  color: #a0a0a0;
  font-size: 0.85rem;
  margin-top: 5px;
}

.modal-actions {
  display: flex;
  gap: 15px;
  margin-top: 10px;
}

.cancel-btn {
  flex: 1;
  padding: 12px;
  background: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 500;
  transition: all 0.3s ease;
}

.cancel-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.submit-btn {
  flex: 1;
  padding: 12px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: bold;
  transition: all 0.3s ease;
}

.submit-btn:hover {
  transform: scale(1.02);
}

.configs-table {
  min-width: 800px;
}

.config-key {
  font-family: 'Consolas', 'Monaco', monospace;
  color: #a855f7;
  font-weight: 600;
  font-size: 0.9rem;
}

.config-value-highlight {
  color: #ffd700;
  font-weight: bold;
  font-size: 1.1rem;
}

.config-unit {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.config-type-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
}

.config-type-badge.string {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.config-type-badge.integer {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.config-type-badge.float {
  background: rgba(16, 185, 129, 0.2);
  color: #10b981;
}

.config-type-badge.boolean {
  background: rgba(236, 72, 153, 0.2);
  color: #ec4899;
}

.config-description {
  color: #a0a0a0;
  font-size: 0.85rem;
  max-width: 300px;
  display: inline-block;
}

.config-input {
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.5);
  border-radius: 6px;
  color: #fff;
  font-size: 0.9rem;
  width: 120px;
  transition: all 0.3s ease;
}

.config-input:focus {
  outline: none;
  border-color: #ffd700;
  background: rgba(255, 215, 0, 0.1);
}

.config-checkbox {
  width: 20px;
  height: 20px;
  accent-color: #ffd700;
  cursor: pointer;
}

.diamond-value {
  color: #e0e0e0;
  font-weight: 500;
}

.diamond-value.jackpot {
  color: #ff6b6b;
  font-weight: bold;
}

.action-btn.cancel {
  background: rgba(255, 255, 255, 0.1);
  color: #a0a0a0;
}

.action-btn.cancel:hover {
  background: rgba(255, 255, 255, 0.2);
}

.action-btn.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.action-btn.disabled:hover {
  background: rgba(59, 130, 246, 0.2);
}

@media (max-width: 1024px) {
  .sidebar {
    width: 60px;
  }
  
  .menu-item span:not(.menu-icon) {
    display: none;
  }
  
  .main-content {
    margin-left: 60px;
  }
  
  .stats-cards {
    grid-template-columns: repeat(2, 1fr);
  }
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
  
  .sidebar {
    position: static;
    width: 100%;
    height: auto;
    display: flex;
    border-right: none;
    border-bottom: 2px solid rgba(255, 215, 0, 0.2);
    padding: 10px;
    overflow-x: auto;
  }
  
  .menu-item {
    flex-direction: column;
    padding: 10px 15px;
    white-space: nowrap;
  }
  
  .main-content {
    margin-left: 0;
    padding: 20px;
  }
  
  .tab-content {
    padding: 20px;
  }
  
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .distribution-item {
    flex-wrap: wrap;
  }
  
  .distribution-item .prize-name {
    width: 100%;
  }
  
  .progress-bar {
    flex: 1;
    min-width: 100px;
  }
}
</style>
