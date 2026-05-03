<template>
  <div class="profile-container">
    <div class="stars-bg">
      <div v-for="i in 50" :key="i" class="star" :style="getStarStyle(i)"></div>
    </div>
    
    <nav class="navbar">
      <div class="nav-left">
        <h1 class="logo glow-text">👤 个人中心</h1>
      </div>
      <div class="nav-right">
        <router-link to="/prize-orders" class="nav-link">📦 我的订单</router-link>
        <router-link to="/lottery-list" class="nav-link">抽奖列表</router-link>
        <router-link v-if="userStore.isAdmin" to="/admin" class="nav-link">后台管理</router-link>
        <button @click="handleLogout" class="logout-button">退出</button>
      </div>
    </nav>
    
    <div class="main-content">
      <div class="profile-card">
        <div class="profile-header">
          <div class="avatar-container">
            <div class="avatar">
              <template v-if="userStore.user?.avatar">
                <img :src="userStore.user.avatar" alt="头像" class="avatar-img" />
              </template>
              <template v-else>
                <span class="avatar-text">{{ userStore.user?.username?.charAt(0)?.toUpperCase() }}</span>
              </template>
            </div>
          </div>
          <div class="profile-info">
            <h2 class="username">
              {{ userStore.user?.nickname || userStore.user?.username }}
            </h2>
            <p class="phone">📱 {{ userStore.user?.phone }}</p>
            <div class="user-details">
              <span v-if="userStore.user?.gender" class="detail-item">
                {{ genderText }}
              </span>
              <span v-if="userStore.user?.age" class="detail-item">
                {{ userStore.user.age }}岁
              </span>
              <span v-if="userStore.user?.province" class="detail-item">
                {{ userStore.user.province }}
              </span>
            </div>
          </div>
          <button class="edit-button" @click="openEditModal">
            ✏️ 编辑资料
          </button>
        </div>
        
        <div class="diamonds-section">
          <div class="diamonds-display">
            <span class="diamonds-icon">💎</span>
            <span class="diamonds-value">{{ userStore.diamonds.toLocaleString() }}</span>
            <span class="diamonds-label">钻石</span>
          </div>
          <button class="purchase-button" @click="openPurchaseModal">
            💎 充值钻石
          </button>
          <p class="diamonds-hint">每次抽奖消耗 1,000 钻石</p>
        </div>
        
        <div class="stats-section">
          <h3 class="section-title">📊 统计信息</h3>
          <div class="stats-grid">
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalSpins }}</span>
              <span class="stat-label">抽奖次数</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalDiamondsSpent.toLocaleString() }}</span>
              <span class="stat-label">消耗钻石</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ lotteryStats.totalDiamondsEarned.toLocaleString() }}</span>
              <span class="stat-label">获得钻石</span>
            </div>
          </div>
        </div>
        
        <div class="inviter-section">
          <h3 class="section-title">🤝 邀请人</h3>
          <div v-if="inviterLoading" class="inviter-loading">
            <span>加载中...</span>
          </div>
          <div v-else-if="inviter" class="inviter-info">
            <div class="inviter-avatar">
              <span class="inviter-avatar-text">{{ inviter.username?.charAt(0)?.toUpperCase() }}</span>
            </div>
            <div class="inviter-detail">
              <span class="inviter-name">{{ inviter.username }}</span>
              <span class="inviter-hint">您是通过邀请码注册</span>
            </div>
          </div>
          <div v-else class="no-inviter">
            <div class="no-inviter-content">
              <span class="no-inviter-text">暂无邀请人</span>
              <button 
                v-if="!userStore.user?.inviter_modified" 
                class="bind-inviter-btn"
                @click="openBindInviterModal"
              >
                🔗 绑定邀请人
              </button>
              <span v-else class="no-inviter-hint">已绑定过邀请人，无法再次绑定</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="history-card">
        <h3 class="section-title">🎫 抽奖记录</h3>
        
        <div v-if="lotteryRecords.length === 0" class="empty-state">
          <p>暂无抽奖记录</p>
          <router-link to="/lottery-list" class="go-lottery">去抽奖</router-link>
        </div>
        
        <div v-else class="history-list">
          <div 
            v-for="record in lotteryRecords" 
            :key="record.id" 
            class="history-item"
            :class="{ 'exchanged': record.is_exchanged }"
          >
            <div class="record-left">
              <span class="record-prize">{{ getPrizeEmoji(record.prize_name) }} {{ record.prize_name }}</span>
              <span class="record-time">{{ formatTime(record.created_at) }}</span>
              <span v-if="record.is_exchanged" class="exchanged-badge">已兑换</span>
            </div>
            <div class="record-right">
              <template v-if="record.diamonds_earned > 0">
                <span class="record-earned">+{{ record.diamonds_earned.toLocaleString() }}</span>
              </template>
              <template v-else-if="record.is_exchanged">
                <span class="exchanged-text">已提交兑换</span>
              </template>
              <template v-else-if="record.prize_id">
                <button 
                  class="exchange-btn"
                  @click="openExchangeModal(record)"
                >
                  🎁 兑换
                </button>
              </template>
              <span class="record-spent">-{{ record.diamonds_spent.toLocaleString() }}</span>
            </div>
          </div>
        </div>
        
        <div v-if="hasMoreRecords" class="load-more">
          <button 
            @click="loadMoreRecords" 
            :disabled="isLoadingRecords"
            class="load-button"
          >
            {{ isLoadingRecords ? '加载中...' : '加载更多' }}
          </button>
        </div>
      </div>
    </div>
    
    <PurchaseDiamondsModal 
      v-model:visible="showPurchaseModal"
      @success="handlePurchaseSuccess"
    />
    
    <div v-if="showEditModal" class="modal-overlay" @click.self="closeEditModal">
      <div class="modal-content edit-profile-modal">
        <div class="modal-header">
          <h3>编辑个人资料</h3>
          <button class="close-btn" @click="closeEditModal">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-section">
            <div class="avatar-upload-section">
              <div class="avatar-upload-container">
                <div class="preview-avatar">
                  <template v-if="formData.avatar">
                    <img :src="formData.avatar" alt="头像预览" class="preview-avatar-img" />
                  </template>
                  <template v-else-if="userStore.user?.avatar">
                    <img :src="userStore.user.avatar" alt="头像" class="preview-avatar-img" />
                  </template>
                  <template v-else>
                    <span class="preview-avatar-text">{{ userStore.user?.username?.charAt(0)?.toUpperCase() }}</span>
                  </template>
                </div>
                <label class="upload-btn">
                  <span>📷 更换头像</span>
                  <input 
                    type="file" 
                    accept="image/*" 
                    style="display: none"
                    @change="handleAvatarUpload"
                  />
                </label>
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">昵称</label>
              <input 
                type="text" 
                v-model="formData.nickname"
                class="form-input"
                placeholder="请输入昵称"
                maxlength="50"
              />
            </div>
            
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">性别</label>
                <select v-model="formData.gender" class="form-select">
                  <option value="">请选择</option>
                  <option value="male">男</option>
                  <option value="female">女</option>
                  <option value="other">保密</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label">年龄</label>
                <input 
                  type="number" 
                  v-model.number="formData.age"
                  class="form-input"
                  placeholder="请输入年龄"
                  min="1"
                  max="150"
                />
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">所在地区</label>
              <div class="region-selects">
                <select 
                  v-model="formData.province" 
                  class="form-select region-select"
                  @change="onProvinceChange"
                >
                  <option value="">请选择省份</option>
                  <option 
                    v-for="province in provinceData" 
                    :key="province.value" 
                    :value="province.value"
                  >
                    {{ province.label }}
                  </option>
                </select>
                <select 
                  v-model="formData.city" 
                  class="form-select region-select"
                  @change="onCityChange"
                  :disabled="!formData.province"
                >
                  <option value="">请选择城市</option>
                  <option 
                    v-for="city in cityData" 
                    :key="city.value" 
                    :value="city.value"
                  >
                    {{ city.label }}
                  </option>
                </select>
                <select 
                  v-model="formData.district" 
                  class="form-select region-select"
                  :disabled="!formData.city"
                >
                  <option value="">请选择区县</option>
                  <option 
                    v-for="district in districtData" 
                    :key="district.value" 
                    :value="district.value"
                  >
                    {{ district.label }}
                  </option>
                </select>
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">详细地址</label>
              <input 
                type="text" 
                v-model="formData.address"
                class="form-input"
                placeholder="请输入详细地址"
                maxlength="255"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">个人简介</label>
              <textarea 
                v-model="formData.bio"
                class="form-textarea"
                placeholder="介绍一下自己吧..."
                maxlength="500"
                rows="3"
              ></textarea>
              <span class="char-count">{{ formData.bio?.length || 0 }}/500</span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="closeEditModal">取消</button>
          <button class="save-btn" @click="saveProfile" :disabled="isSaving">
            {{ isSaving ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showBindInviterModal" class="modal-overlay" @click.self="closeBindInviterModal">
      <div class="modal-content bind-inviter-modal">
        <div class="modal-header">
          <h3>绑定邀请人</h3>
          <button class="close-btn" @click="closeBindInviterModal">&times;</button>
        </div>
        <div class="modal-body">
          <p class="bind-hint">
            请输入邀请人的邀请码进行绑定（只能绑定一次）
          </p>
          <div class="form-group">
            <label class="form-label">邀请码</label>
            <input 
              type="text" 
              v-model="inviteCodeInput"
              class="form-input"
              placeholder="请输入邀请码"
              maxlength="20"
            />
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="closeBindInviterModal">取消</button>
          <button class="save-btn" @click="bindInviter" :disabled="isBinding || !inviteCodeInput">
            {{ isBinding ? '绑定中...' : '确认绑定' }}
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showExchangeModal" class="modal-overlay" @click.self="closeExchangeModal">
      <div class="modal-content exchange-modal">
        <div class="modal-header">
          <h3>🎁 奖品兑换</h3>
          <button class="close-btn" @click="closeExchangeModal">&times;</button>
        </div>
        
        <div class="modal-body">
          <div v-if="selectedPrize" class="prize-info-section">
            <div class="prize-display">
              <span class="prize-emoji">{{ getPrizeEmoji(selectedPrize.prize_name) }}</span>
              <span class="prize-name">{{ selectedPrize.prize_name }}</span>
            </div>
          </div>
          
          <div class="form-section">
            <div class="form-group">
              <label class="form-label">收货人姓名 <span class="required">*</span></label>
              <input 
                type="text" 
                v-model="exchangeForm.receiver_name"
                class="form-input"
                placeholder="请输入收货人姓名"
                maxlength="50"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">收货人电话 <span class="required">*</span></label>
              <input 
                type="text" 
                v-model="exchangeForm.receiver_phone"
                class="form-input"
                placeholder="请输入手机号"
                maxlength="11"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">所在地区 <span class="required">*</span></label>
              <div class="region-selects">
                <select 
                  v-model="exchangeForm.province" 
                  class="form-select region-select"
                  @change="onExchangeProvinceChange"
                >
                  <option value="">请选择省份</option>
                  <option 
                    v-for="province in provinceData" 
                    :key="province.value" 
                    :value="province.value"
                  >
                    {{ province.label }}
                  </option>
                </select>
                <select 
                  v-model="exchangeForm.city" 
                  class="form-select region-select"
                  @change="onExchangeCityChange"
                  :disabled="!exchangeForm.province"
                >
                  <option value="">请选择城市</option>
                  <option 
                    v-for="city in exchangeCityData" 
                    :key="city.value" 
                    :value="city.value"
                  >
                    {{ city.label }}
                  </option>
                </select>
                <select 
                  v-model="exchangeForm.district" 
                  class="form-select region-select"
                  :disabled="!exchangeForm.city"
                >
                  <option value="">请选择区县</option>
                  <option 
                    v-for="district in exchangeDistrictData" 
                    :key="district.value" 
                    :value="district.value"
                  >
                    {{ district.label }}
                  </option>
                </select>
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">详细地址 <span class="required">*</span></label>
              <input 
                type="text" 
                v-model="exchangeForm.address"
                class="form-input"
                placeholder="请输入详细地址，如街道、门牌号等"
                maxlength="255"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">邮编</label>
              <input 
                type="text" 
                v-model="exchangeForm.postal_code"
                class="form-input"
                placeholder="请输入邮编（选填）"
                maxlength="10"
              />
            </div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="cancel-btn" @click="closeExchangeModal">取消</button>
          <button class="save-btn" @click="submitExchange" :disabled="isSubmittingExchange || !isExchangeFormValid">
            {{ isSubmittingExchange ? '提交中...' : '确认兑换' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { LotteryRecord as LotteryRecordType, User } from '../types'
import PurchaseDiamondsModal from '../components/PurchaseDiamondsModal.vue'
import { provinceData, getCityData, getDistrictData } from '../data/regionData'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const lotteryRecords = ref<LotteryRecordType[]>([])
const isLoadingRecords = ref(false)
const currentPage = ref(1)
const hasMoreRecords = ref(true)
const showPurchaseModal = ref(false)
const inviter = ref<{ id: number; username: string } | null>(null)
const inviterLoading = ref(false)

const showEditModal = ref(false)
const showBindInviterModal = ref(false)
const isSaving = ref(false)
const isBinding = ref(false)
const inviteCodeInput = ref('')

const formData = ref({
  nickname: '',
  age: null as number | null,
  gender: '',
  province: '',
  city: '',
  district: '',
  address: '',
  bio: '',
  avatar: ''
})

const cityData = ref<{ value: string; label: string }[]>([])
const districtData = ref<{ value: string; label: string }[]>([])

const lotteryStats = computed(() => {
  const totalSpins = lotteryRecords.value.length
  const totalDiamondsSpent = lotteryRecords.value.reduce((sum, r) => sum + r.diamonds_spent, 0)
  const totalDiamondsEarned = lotteryRecords.value.reduce((sum, r) => sum + r.diamonds_earned, 0)
  return {
    totalSpins,
    totalDiamondsSpent,
    totalDiamondsEarned
  }
})

const genderText = computed(() => {
  const gender = userStore.user?.gender
  if (gender === 'male') return '男'
  if (gender === 'female') return '女'
  if (gender === 'other') return '保密'
  return ''
})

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

const prizeEmojis: { [key: string]: string } = {
  '苹果手机': '📱',
  '华为手机': '📲',
  '苹果笔记本电脑': '💻',
  '1000元现金': '💰',
  '布娃娃': '🧸',
  '赛车玩具': '🏎️',
  '水杯': '🥤',
  '手链': '📿',
  '羽绒服': '🧥',
  '1000钻石': '💎'
}

const getPrizeEmoji = (prizeName: string) => {
  return prizeEmojis[prizeName] || '🎁'
}

const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

const openPurchaseModal = () => {
  showPurchaseModal.value = true
}

const handlePurchaseSuccess = () => {
  userStore.refreshUserInfo()
}

const fetchLotteryRecords = async (page: number = 1, append: boolean = false) => {
  if (isLoadingRecords.value) return
  
  isLoadingRecords.value = true
  try {
    const response = await api.get('/lottery/history', {
      params: {
        page,
        page_size: 20
      }
    })
    
    const data = response.data.data
    if (append) {
      lotteryRecords.value = [...lotteryRecords.value, ...data]
    } else {
      lotteryRecords.value = data
    }
    
    hasMoreRecords.value = data.length === 20
  } catch (err) {
    console.error('Failed to fetch lottery records:', err)
  } finally {
    isLoadingRecords.value = false
  }
}

const loadMoreRecords = () => {
  currentPage.value += 1
  fetchLotteryRecords(currentPage.value, true)
}

const fetchInviter = async () => {
  inviterLoading.value = true
  try {
    const response = await api.get('/invite/inviter')
    if (response.data.success && response.data.data) {
      inviter.value = response.data.data
    }
  } catch (err) {
    console.error('Failed to fetch inviter:', err)
  } finally {
    inviterLoading.value = false
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const initFormData = () => {
  const user = userStore.user
  if (user) {
    formData.value = {
      nickname: user.nickname || '',
      age: user.age || null,
      gender: user.gender || '',
      province: user.province || '',
      city: user.city || '',
      district: user.district || '',
      address: user.address || '',
      bio: user.bio || '',
      avatar: user.avatar || ''
    }
    
    if (formData.value.province) {
      cityData.value = getCityData(formData.value.province)
    }
    if (formData.value.city) {
      districtData.value = getDistrictData(formData.value.province, formData.value.city)
    }
  }
}

const openEditModal = () => {
  initFormData()
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
}

const onProvinceChange = () => {
  formData.value.city = ''
  formData.value.district = ''
  cityData.value = getCityData(formData.value.province)
  districtData.value = []
}

const onCityChange = () => {
  formData.value.district = ''
  districtData.value = getDistrictData(formData.value.province, formData.value.city)
}

const handleAvatarUpload = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return
  
  const reader = new FileReader()
  reader.onload = (e) => {
    const result = e.target?.result as string
    formData.value.avatar = result
  }
  reader.readAsDataURL(file)
}

const saveProfile = async () => {
  isSaving.value = true
  try {
    const updateData: Record<string, any> = {}
    
    if (formData.value.nickname) updateData.nickname = formData.value.nickname
    if (formData.value.age !== null && formData.value.age !== undefined) updateData.age = formData.value.age
    if (formData.value.gender) updateData.gender = formData.value.gender
    if (formData.value.province) updateData.province = formData.value.province
    if (formData.value.city) updateData.city = formData.value.city
    if (formData.value.district) updateData.district = formData.value.district
    if (formData.value.address) updateData.address = formData.value.address
    if (formData.value.bio) updateData.bio = formData.value.bio
    if (formData.value.avatar) updateData.avatar = formData.value.avatar
    
    const response = await api.put('/users/profile', updateData)
    if (response.data) {
      userStore.updateUserInfo(response.data)
      alert('保存成功')
      closeEditModal()
    }
  } catch (err: any) {
    console.error('Failed to save profile:', err)
    alert(err.response?.data?.detail || '保存失败，请重试')
  } finally {
    isSaving.value = false
  }
}

const openBindInviterModal = () => {
  inviteCodeInput.value = ''
  showBindInviterModal.value = true
}

const closeBindInviterModal = () => {
  showBindInviterModal.value = false
}

const bindInviter = async () => {
  if (!inviteCodeInput.value.trim()) {
    alert('请输入邀请码')
    return
  }
  
  isBinding.value = true
  try {
    const response = await api.put('/users/profile/inviter', {
      invite_code: inviteCodeInput.value.trim()
    })
    if (response.data.success) {
      alert('绑定成功')
      userStore.updateUserInfo({
        ...userStore.user!,
        inviter_modified: true
      })
      fetchInviter()
      closeBindInviterModal()
    }
  } catch (err: any) {
    console.error('Failed to bind inviter:', err)
    alert(err.response?.data?.detail || '绑定失败，请检查邀请码是否正确')
  } finally {
    isBinding.value = false
  }
}

const showExchangeModal = ref(false)
const selectedPrize = ref<LotteryRecordType | null>(null)
const isSubmittingExchange = ref(false)

const exchangeForm = ref({
  lottery_record_id: 0,
  receiver_name: '',
  receiver_phone: '',
  province: '',
  city: '',
  district: '',
  address: '',
  postal_code: ''
})

const exchangeCityData = ref<{ value: string; label: string }[]>([])
const exchangeDistrictData = ref<{ value: string; label: string }[]>([])

const isExchangeFormValid = computed(() => {
  return (
    exchangeForm.value.receiver_name.trim() !== '' &&
    exchangeForm.value.receiver_phone.trim() !== '' &&
    exchangeForm.value.province.trim() !== '' &&
    exchangeForm.value.city.trim() !== '' &&
    exchangeForm.value.district.trim() !== '' &&
    exchangeForm.value.address.trim() !== ''
  )
})

const initExchangeForm = () => {
  const user = userStore.user
  exchangeForm.value = {
    lottery_record_id: selectedPrize.value?.id || 0,
    receiver_name: user?.nickname || user?.username || '',
    receiver_phone: user?.phone || '',
    province: user?.province || '',
    city: user?.city || '',
    district: user?.district || '',
    address: user?.address || '',
    postal_code: ''
  }
  
  if (exchangeForm.value.province) {
    exchangeCityData.value = getCityData(exchangeForm.value.province)
  }
  if (exchangeForm.value.city) {
    exchangeDistrictData.value = getDistrictData(exchangeForm.value.province, exchangeForm.value.city)
  }
}

const openExchangeModal = (record: LotteryRecordType) => {
  selectedPrize.value = record
  initExchangeForm()
  showExchangeModal.value = true
}

const closeExchangeModal = () => {
  showExchangeModal.value = false
  selectedPrize.value = null
}

const onExchangeProvinceChange = () => {
  exchangeForm.value.city = ''
  exchangeForm.value.district = ''
  exchangeCityData.value = getCityData(exchangeForm.value.province)
  exchangeDistrictData.value = []
}

const onExchangeCityChange = () => {
  exchangeForm.value.district = ''
  exchangeDistrictData.value = getDistrictData(exchangeForm.value.province, exchangeForm.value.city)
}

const submitExchange = async () => {
  if (!isExchangeFormValid.value) {
    alert('请填写完整的收货信息')
    return
  }
  
  isSubmittingExchange.value = true
  try {
    const response = await api.post('/prize-exchange', exchangeForm.value)
    if (response.data) {
      alert('兑换成功！您可以在"我的订单"中查看订单状态')
      closeExchangeModal()
      fetchLotteryRecords(1, false)
    }
  } catch (err: any) {
    console.error('Failed to submit exchange:', err)
    alert(err.response?.data?.detail || '兑换失败，请重试')
  } finally {
    isSubmittingExchange.value = false
  }
}

watch(() => userStore.user, (newUser) => {
  if (newUser) {
    initFormData()
  }
}, { deep: true })

onMounted(() => {
  fetchLotteryRecords()
  fetchInviter()
  initFormData()
})
</script>

<style scoped>
.profile-container {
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
  gap: 20px;
}

.profile-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 550px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
  padding-bottom: 25px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  position: relative;
}

.avatar-container {
  position: relative;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.4);
  overflow: hidden;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-text {
  font-size: 2.5rem;
  font-weight: bold;
  color: #1a1a2e;
}

.profile-info {
  flex: 1;
}

.profile-info h2 {
  color: #fff;
  font-size: 1.5rem;
  margin-bottom: 5px;
}

.profile-info .phone {
  color: #a0a0a0;
  font-size: 0.95rem;
  margin-bottom: 8px;
}

.user-details {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.detail-item {
  padding: 4px 10px;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 12px;
  font-size: 0.85rem;
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.edit-button {
  position: absolute;
  top: 0;
  right: 0;
  padding: 8px 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.edit-button:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.diamonds-section {
  text-align: center;
  margin-bottom: 25px;
  padding: 20px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
  border-radius: 15px;
  border: 1px solid rgba(102, 126, 234, 0.3);
}

.diamonds-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 15px;
}

.diamonds-icon {
  font-size: 1.5rem;
}

.diamonds-value {
  font-size: 2.5rem;
  font-weight: bold;
  color: #ffd700;
}

.diamonds-label {
  color: #e0e0e0;
  font-size: 1rem;
}

.purchase-button {
  padding: 10px 30px;
  font-size: 1rem;
  font-weight: bold;
  color: #1a1a2e;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 10px;
}

.purchase-button:hover {
  transform: scale(1.05);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.diamonds-hint {
  color: #a0a0a0;
  font-size: 0.85rem;
}

.section-title {
  color: #ffd700;
  font-size: 1.2rem;
  margin-bottom: 15px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #fff;
}

.stat-label {
  color: #a0a0a0;
  font-size: 0.85rem;
  margin-top: 5px;
}

.history-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  padding: 30px;
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 600px;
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

.history-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  transition: all 0.3s ease;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

.record-left {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.record-prize {
  color: #fff;
  font-size: 1rem;
}

.record-time {
  color: #a0a0a0;
  font-size: 0.8rem;
}

.record-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
}

.record-spent {
  color: #ff6b6b;
  font-weight: 500;
}

.record-earned {
  color: #22c55e;
  font-weight: 500;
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

.inviter-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.inviter-loading {
  text-align: center;
  padding: 20px;
  color: #a0a0a0;
}

.inviter-info {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.2);
}

.inviter-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
}

.inviter-avatar-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fff;
}

.inviter-detail {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.inviter-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #fff;
}

.inviter-hint {
  font-size: 0.85rem;
  color: #a0a0a0;
}

.no-inviter {
  padding: 20px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: 12px;
}

.no-inviter-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.no-inviter-text {
  color: #666;
  font-size: 0.9rem;
}

.bind-inviter-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.bind-inviter-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.no-inviter-hint {
  color: #555;
  font-size: 0.8rem;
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
  padding: 20px;
}

.modal-content {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-radius: 20px;
  border: 2px solid rgba(255, 215, 0, 0.3);
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.edit-profile-modal {
  max-width: 550px;
}

.bind-inviter-modal {
  max-width: 400px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-header h3 {
  color: #ffd700;
  margin: 0;
  font-size: 1.3rem;
}

.close-btn {
  background: transparent;
  border: none;
  color: #a0a0a0;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.modal-body {
  flex: 1;
  padding: 25px;
  overflow-y: auto;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.avatar-upload-section {
  display: flex;
  justify-content: center;
}

.avatar-upload-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.preview-avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.4);
  overflow: hidden;
}

.preview-avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-avatar-text {
  font-size: 2.5rem;
  font-weight: bold;
  color: #1a1a2e;
}

.upload-btn {
  padding: 10px 25px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.upload-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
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

.form-input,
.form-select,
.form-textarea {
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.08);
}

.form-input:disabled,
.form-select:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-select {
  cursor: pointer;
}

.form-select option {
  background: #1a1a2e;
  color: #fff;
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
}

.char-count {
  text-align: right;
  color: #666;
  font-size: 0.8rem;
  margin-top: 5px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.region-selects {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.region-select {
  font-size: 0.85rem;
}

.bind-hint {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin-bottom: 20px;
  text-align: center;
  line-height: 1.5;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  padding: 20px 25px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.cancel-btn,
.save-btn {
  padding: 12px 30px;
  border-radius: 20px;
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cancel-btn {
  background: transparent;
  color: #a0a0a0;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.cancel-btn:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
}

.save-btn {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
}

.save-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4);
}

.save-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.history-item.exchanged {
  opacity: 0.6;
}

.exchanged-badge {
  padding: 2px 8px;
  background: rgba(107, 114, 128, 0.2);
  color: #9ca3af;
  border-radius: 8px;
  font-size: 0.75rem;
}

.exchanged-text {
  color: #9ca3af;
  font-size: 0.85rem;
}

.exchange-btn {
  padding: 6px 16px;
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
  margin-bottom: 4px;
}

.exchange-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(34, 197, 94, 0.4);
}

.exchange-modal {
  max-width: 500px;
}

.prize-info-section {
  padding: 15px;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(255, 140, 0, 0.1) 100%);
  border-radius: 12px;
  margin-bottom: 20px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.prize-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
}

.prize-display .prize-emoji {
  font-size: 3rem;
}

.prize-display .prize-name {
  color: #fff;
  font-size: 1.2rem;
  font-weight: 600;
}

.required {
  color: #ff6b6b;
  margin-left: 2px;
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
  
  .profile-card,
  .history-card {
    padding: 20px;
  }
  
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
  
  .edit-button {
    position: relative;
    margin-top: 10px;
  }
  
  .user-details {
    justify-content: center;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-item {
    flex-direction: row;
    justify-content: space-between;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .region-selects {
    grid-template-columns: 1fr;
  }
  
  .modal-content {
    margin: 10px;
  }
}
</style>
