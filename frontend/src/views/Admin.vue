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
        <router-link to="/lottery" class="nav-link">返回抽奖</router-link>
        <router-link to="/profile" class="nav-link">个人中心</router-link>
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
      <div class="menu-item" :class="{ active: activeTab === 'shipments' }" @click="activeTab = 'shipments'">
        <span class="menu-icon">📦</span>
        <span>发货管理</span>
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
          <table class="data-table records-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>用户ID</th>
                <th>奖品</th>
                <th>消耗钻石</th>
                <th>获得钻石</th>
                <th>兑换状态</th>
                <th>发货状态</th>
                <th>抽奖时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="record in records" :key="record.id" :class="{ 'exchanged-row': record.is_exchanged }">
                <td>{{ record.id }}</td>
                <td>{{ record.user_id }}</td>
                <td>
                  <span v-if="record.prize_emoji">{{ record.prize_emoji }}</span>
                  {{ record.prize_name }}
                </td>
                <td>{{ record.diamonds_spent.toLocaleString() }}</td>
                <td>{{ record.diamonds_earned.toLocaleString() }}</td>
                <td>
                  <span class="status-badge" :class="record.is_exchanged ? 'exchanged' : 'not-exchanged'">
                    {{ record.is_exchanged ? '已兑换' : '未兑换' }}
                  </span>
                </td>
                <td>
                  <template v-if="record.exchange_order">
                    <span class="status-badge shipment-badge" :class="getStatusBadgeClass(record.exchange_order.status)">
                      {{ getStatusLabel(record.exchange_order.status) }}
                    </span>
                  </template>
                  <template v-else>
                    <span class="status-badge shipment-badge no-order">
                      -
                    </span>
                  </template>
                </td>
                <td>{{ formatTime(record.created_at) }}</td>
                <td>
                  <div class="action-buttons">
                    <button 
                      v-if="record.exchange_order"
                      class="action-btn detail"
                      @click="openShipmentDetail(record.exchange_order!)"
                    >
                      发货详情
                    </button>
                  </div>
                </td>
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
      
      <div v-if="activeTab === 'shipments'" class="tab-content">
        <h2 class="tab-title">📦 发货管理</h2>
        
        <div class="search-bar">
          <input 
            v-model="shipmentUserSearch" 
            type="number" 
            class="search-input" 
            placeholder="用户ID..."
          />
          <select v-model="shipmentStatusFilter" class="filter-select" @change="searchShipmentOrders">
            <option value="">全部状态</option>
            <option value="pending">待发货</option>
            <option value="shipped">已发货</option>
            <option value="received">已收货</option>
          </select>
          <button class="search-btn" @click="searchShipmentOrders">搜索</button>
        </div>
        
        <div class="table-container">
          <table class="data-table shipments-table">
            <thead>
              <tr>
                <th>订单号</th>
                <th>用户ID</th>
                <th>用户名</th>
                <th>奖品</th>
                <th>收货人</th>
                <th>联系电话</th>
                <th>收货地址</th>
                <th>物流信息</th>
                <th>状态</th>
                <th>创建时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in shipmentOrders" :key="order.id">
                <td class="order-no">{{ order.order_no }}</td>
                <td>{{ order.user_id }}</td>
                <td>{{ order.username || '-' }}</td>
                <td>
                  <span v-if="order.prize_emoji">{{ order.prize_emoji }}</span>
                  {{ order.prize_name }}
                </td>
                <td>{{ order.receiver_name }}</td>
                <td>{{ order.receiver_phone }}</td>
                <td class="address-cell">
                  <div class="address-full">
                    {{ order.province }}{{ order.city }}{{ order.district }}{{ order.address }}
                  </div>
                  <div v-if="order.postal_code" class="postal-code">
                    邮编: {{ order.postal_code }}
                  </div>
                </td>
                <td class="logistics-cell">
                  <template v-if="order.logistics_company && order.logistics_no">
                    <div class="logistics-company">{{ order.logistics_company }}</div>
                    <div class="logistics-no">{{ order.logistics_no }}</div>
                  </template>
                  <template v-else>
                    <span class="no-logistics">未发货</span>
                  </template>
                </td>
                <td>
                  <span class="status-badge shipment-badge" :class="getStatusBadgeClass(order.status)">
                    {{ getStatusLabel(order.status) }}
                  </span>
                </td>
                <td>{{ formatTime(order.created_at) }}</td>
                <td>
                  <div class="action-buttons">
                    <button 
                      class="action-btn detail"
                      @click="openShipmentDetail(order)"
                    >
                      详情
                    </button>
                    <button 
                      class="action-btn edit"
                      @click="openShipmentEdit(order)"
                    >
                      {{ order.status === 'pending' ? '发货' : '编辑' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="shipmentOrders.length === 0" class="empty-state">
          暂无兑换订单
        </div>
        
        <div class="pagination">
          <button 
            @click="() => { shipmentPage.value--; fetchShipmentOrders() }" 
            :disabled="shipmentPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">第 {{ shipmentPage }} 页</span>
          <button 
            @click="() => { shipmentPage.value++; fetchShipmentOrders() }"
            :disabled="shipmentOrders.length < shipmentPageSize"
            class="page-btn"
          >
            下一页
          </button>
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
    
    <div v-if="showShipmentDetailModal" class="modal-overlay" @click.self="closeShipmentDetail">
      <div class="modal-content shipment-detail-modal">
        <h3 class="modal-title">📦 订单详情</h3>
        
        <template v-if="selectedShipmentOrder">
          <div class="shipment-detail-content">
            <div class="detail-section">
              <h4 class="section-header">基本信息</h4>
              <div class="detail-grid">
                <div class="detail-item">
                  <span class="detail-label">订单号:</span>
                  <span class="detail-value order-no">{{ selectedShipmentOrder.order_no }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">用户ID:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.user_id }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">用户名:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.username || '-' }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">状态:</span>
                  <span class="status-badge shipment-badge" :class="getStatusBadgeClass(selectedShipmentOrder.status)">
                    {{ getStatusLabel(selectedShipmentOrder.status) }}
                  </span>
                </div>
              </div>
            </div>
            
            <div class="detail-section">
              <h4 class="section-header">奖品信息</h4>
              <div class="prize-detail">
                <span class="prize-emoji-big">{{ selectedShipmentOrder.prize_emoji || '🎁' }}</span>
                <span class="prize-name-big">{{ selectedShipmentOrder.prize_name }}</span>
              </div>
            </div>
            
            <div class="detail-section">
              <h4 class="section-header">收货信息</h4>
              <div class="detail-grid">
                <div class="detail-item">
                  <span class="detail-label">收货人:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.receiver_name }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">联系电话:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.receiver_phone }}</span>
                </div>
                <div class="detail-item full-width">
                  <span class="detail-label">收货地址:</span>
                  <span class="detail-value address-full">
                    {{ selectedShipmentOrder.province }}{{ selectedShipmentOrder.city }}{{ selectedShipmentOrder.district }}{{ selectedShipmentOrder.address }}
                  </span>
                </div>
                <div class="detail-item" v-if="selectedShipmentOrder.postal_code">
                  <span class="detail-label">邮编:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.postal_code }}</span>
                </div>
              </div>
            </div>
            
            <div class="detail-section" v-if="selectedShipmentOrder.logistics_company || selectedShipmentOrder.logistics_no">
              <h4 class="section-header">物流信息</h4>
              <div class="detail-grid">
                <div class="detail-item">
                  <span class="detail-label">物流公司:</span>
                  <span class="detail-value">{{ selectedShipmentOrder.logistics_company || '-' }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">物流单号:</span>
                  <span class="detail-value logistics-no">{{ selectedShipmentOrder.logistics_no || '-' }}</span>
                </div>
              </div>
            </div>
            
            <div class="detail-section" v-if="selectedShipmentOrder.admin_note">
              <h4 class="section-header">管理员备注</h4>
              <div class="admin-note-content">
                {{ selectedShipmentOrder.admin_note }}
              </div>
            </div>
            
            <div class="detail-section">
              <h4 class="section-header">时间记录</h4>
              <div class="detail-grid">
                <div class="detail-item">
                  <span class="detail-label">订单创建:</span>
                  <span class="detail-value">{{ formatTime(selectedShipmentOrder.created_at) }}</span>
                </div>
                <div class="detail-item" v-if="selectedShipmentOrder.shipped_at">
                  <span class="detail-label">发货时间:</span>
                  <span class="detail-value">{{ formatTime(selectedShipmentOrder.shipped_at) }}</span>
                </div>
                <div class="detail-item" v-if="selectedShipmentOrder.received_at">
                  <span class="detail-label">收货时间:</span>
                  <span class="detail-value">{{ formatTime(selectedShipmentOrder.received_at) }}</span>
                </div>
              </div>
            </div>
          </div>
        </template>
        
        <div class="modal-actions">
          <button type="button" class="cancel-btn" @click="closeShipmentDetail">
            关闭
          </button>
          <button 
            v-if="selectedShipmentOrder"
            type="button" 
            class="submit-btn" 
            @click="closeShipmentDetail(); openShipmentEdit(selectedShipmentOrder!)"
          >
            编辑
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showShipmentEditModal" class="modal-overlay" @click.self="closeShipmentEdit">
      <div class="modal-content shipment-edit-modal">
        <h3 class="modal-title">
          {{ editingShipmentOrder?.status === 'pending' ? '📦 发货' : '✏️ 编辑订单' }}
        </h3>
        
        <form @submit.prevent="saveShipmentEdit" class="shipment-edit-form">
          <div class="form-group">
            <label class="form-label">当前状态</label>
            <div class="status-display">
              <span 
                class="status-badge shipment-badge" 
                :class="editingShipmentOrder ? getStatusBadgeClass(editingShipmentOrder.status) : ''"
              >
                {{ editingShipmentOrder ? getStatusLabel(editingShipmentOrder.status) : '' }}
              </span>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">修改状态</label>
            <select v-model="shipmentEditForm.status" class="form-select">
              <option value="pending">待发货</option>
              <option value="shipped">已发货</option>
              <option value="received">已收货</option>
            </select>
            <p class="form-hint">修改状态会自动记录时间</p>
          </div>
          
          <div class="form-group">
            <label class="form-label">物流公司</label>
            <input 
              type="text" 
              v-model="shipmentEditForm.logistics_company"
              class="form-input"
              placeholder="例如: 顺丰速运、中通快递等"
              maxlength="100"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">物流单号</label>
            <input 
              type="text" 
              v-model="shipmentEditForm.logistics_no"
              class="form-input"
              placeholder="请输入物流单号"
              maxlength="100"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">管理员备注</label>
            <textarea 
              v-model="shipmentEditForm.admin_note"
              class="form-textarea"
              placeholder="备注信息（可选）"
              rows="3"
            ></textarea>
          </div>
          
          <div class="modal-actions">
            <button type="button" class="cancel-btn" @click="closeShipmentEdit">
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { User, Prize, LotteryRecord, LotteryStats, SystemConfig, PrizeExchangeOrder, PrizeExchangeStatus } from '../types'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref<'stats' | 'users' | 'prizes' | 'records' | 'shipments' | 'configs'>('stats')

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

const records = ref<LotteryRecord[]>([])
const recordUserSearch = ref('')
const recordPage = ref(1)
const recordPageSize = 10

const configs = ref<SystemConfig[]>([])
const editingConfigId = ref<number | null>(null)
const editingConfigKey = ref<string>('')
const editingConfigValue = ref<any>('')
const configPage = ref(1)
const configPageSize = 20

const shipmentOrders = ref<PrizeExchangeOrder[]>([])
const shipmentPage = ref(1)
const shipmentPageSize = 10
const shipmentStatusFilter = ref<PrizeExchangeStatus | ''>('')
const shipmentUserSearch = ref('')

const showShipmentDetailModal = ref(false)
const selectedShipmentOrder = ref<PrizeExchangeOrder | null>(null)

const showShipmentEditModal = ref(false)
const editingShipmentOrder = ref<PrizeExchangeOrder | null>(null)
const shipmentEditForm = ref({
  logistics_company: '',
  logistics_no: '',
  admin_note: '',
  status: 'pending' as PrizeExchangeStatus
})

const getStatusLabel = (status: PrizeExchangeStatus): string => {
  const labels: Record<PrizeExchangeStatus, string> = {
    pending: '待发货',
    shipped: '已发货',
    received: '已收货'
  }
  return labels[status] || '未知'
}

const getStatusBadgeClass = (status: PrizeExchangeStatus): string => {
  const classes: Record<PrizeExchangeStatus, string> = {
    pending: 'pending',
    shipped: 'shipped',
    received: 'received'
  }
  return classes[status] || 'pending'
}

const fetchShipmentOrders = async () => {
  try {
    const params: any = {
      page: shipmentPage.value,
      page_size: shipmentPageSize.value
    }
    if (shipmentStatusFilter.value) {
      params.status = shipmentStatusFilter.value
    }
    if (shipmentUserSearch.value) {
      params.user_id = parseInt(shipmentUserSearch.value)
    }
    
    const response = await api.get('/prize-exchange/admin/orders', { params })
    shipmentOrders.value = response.data.data.data
  } catch (err) {
    console.error('Failed to fetch shipment orders:', err)
  }
}

const searchShipmentOrders = () => {
  shipmentPage.value = 1
  fetchShipmentOrders()
}

const openShipmentDetail = (order: PrizeExchangeOrder) => {
  selectedShipmentOrder.value = order
  showShipmentDetailModal.value = true
}

const closeShipmentDetail = () => {
  showShipmentDetailModal.value = false
  selectedShipmentOrder.value = null
}

const openShipmentEdit = (order: PrizeExchangeOrder) => {
  editingShipmentOrder.value = order
  shipmentEditForm.value = {
    logistics_company: order.logistics_company || '',
    logistics_no: order.logistics_no || '',
    admin_note: order.admin_note || '',
    status: order.status
  }
  showShipmentEditModal.value = true
}

const closeShipmentEdit = () => {
  showShipmentEditModal.value = false
  editingShipmentOrder.value = null
  shipmentEditForm.value = {
    logistics_company: '',
    logistics_no: '',
    admin_note: '',
    status: 'pending'
  }
}

const saveShipmentEdit = async () => {
  if (!editingShipmentOrder.value) return
  
  try {
    const response = await api.put(
      `/prize-exchange/admin/orders/${editingShipmentOrder.value.id}`,
      shipmentEditForm.value
    )
    if (response.data) {
      alert('保存成功！')
      closeShipmentEdit()
      fetchShipmentOrders()
    }
  } catch (err: any) {
    console.error('Failed to save shipment:', err)
    alert(err.response?.data?.detail || '保存失败')
  }
}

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
    
    const response = await api.get('/users/', { params })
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

const fetchRecords = async () => {
  try {
    const params: any = {
      page: recordPage.value,
      page_size: recordPageSize
    }
    if (recordUserSearch.value) {
      params.user_id = parseInt(recordUserSearch.value)
    }
    
    const response = await api.get('/lottery/records', { params })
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
    const response = await api.get('/system/configs', {
      params: {
        page: configPage.value,
        page_size: configPageSize.value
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
  editingConfigKey.value = config.config_key
  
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
  editingConfigKey.value = ''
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
  if (newTab === 'shipments') fetchShipmentOrders()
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

.admin-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 500;
}

.admin-badge.yes {
  background: rgba(168, 85, 247, 0.2);
  color: #a855f7;
}

.admin-badge.no {
  background: rgba(255, 255, 255, 0.1);
  color: #a0a0a0;
}

.prize-emoji {
  font-size: 1.5rem;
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

.diamond-value {
  color: #e0e0e0;
  font-weight: 500;
}

.diamond-value.jackpot {
  color: #ff6b6b;
  font-weight: bold;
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

.action-btn.detail {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.action-btn.detail:hover {
  background: rgba(59, 130, 246, 0.3);
}

.status-badge.exchanged {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.status-badge.not-exchanged {
  background: rgba(156, 163, 175, 0.2);
  color: #9ca3af;
}

.shipment-badge.pending {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.shipment-badge.shipped {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.shipment-badge.received {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.shipment-badge.no-order {
  background: rgba(156, 163, 175, 0.1);
  color: #9ca3af;
}

.exchanged-row {
  background: rgba(34, 197, 94, 0.03);
}

.shipments-table {
  min-width: 1200px;
}

.shipments-table .order-no {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 0.85rem;
  color: #ffd700;
  font-weight: 600;
}

.address-cell {
  min-width: 200px;
}

.address-cell .address-full {
  color: #e0e0e0;
  font-size: 0.85rem;
  line-height: 1.4;
}

.address-cell .postal-code {
  color: #a0a0a0;
  font-size: 0.75rem;
  margin-top: 4px;
}

.logistics-cell {
  min-width: 120px;
}

.logistics-cell .logistics-company {
  color: #e0e0e0;
  font-size: 0.85rem;
}

.logistics-cell .logistics-no {
  color: #a0a0a0;
  font-size: 0.75rem;
  margin-top: 4px;
  font-family: 'Consolas', 'Monaco', monospace;
}

.logistics-cell .no-logistics {
  color: #9ca3af;
  font-size: 0.85rem;
}

.shipment-detail-modal {
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
}

.shipment-detail-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-section {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 15px;
}

.section-header {
  color: #ffd700;
  font-size: 0.95rem;
  font-weight: 600;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px 20px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-item.full-width {
  grid-column: 1 / -1;
}

.detail-label {
  color: #a0a0a0;
  font-size: 0.8rem;
}

.detail-value {
  color: #e0e0e0;
  font-size: 0.9rem;
}

.detail-value.order-no,
.detail-value.logistics-no {
  font-family: 'Consolas', 'Monaco', monospace;
  color: #ffd700;
}

.detail-value.address-full {
  line-height: 1.5;
}

.prize-detail {
  display: flex;
  align-items: center;
  gap: 12px;
}

.prize-emoji-big {
  font-size: 2.5rem;
}

.prize-name-big {
  color: #e0e0e0;
  font-size: 1.1rem;
  font-weight: 600;
}

.admin-note-content {
  background: rgba(255, 255, 255, 0.05);
  padding: 12px;
  border-radius: 8px;
  color: #e0e0e0;
  font-size: 0.9rem;
  line-height: 1.5;
  white-space: pre-wrap;
}

.shipment-edit-modal {
  max-width: 450px;
}

.shipment-edit-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.status-display {
  display: flex;
  align-items: center;
}

.form-textarea {
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  transition: all 0.3s ease;
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}

.form-textarea:focus {
  outline: none;
  border-color: #ffd700;
}

.form-textarea::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.form-select {
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.form-select:focus {
  outline: none;
  border-color: #ffd700;
}

.form-select option {
  background: #1a1a2e;
}

.records-table {
  min-width: 900px;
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