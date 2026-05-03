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
      <div class="menu-item" :class="{ active: activeTab === 'dashboard' }" @click="activeTab = 'dashboard'">
        <span class="menu-icon">📈</span>
        <span>数据概览</span>
      </div>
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
      <div class="menu-item" :class="{ active: activeTab === 'ranking' }" @click="activeTab = 'ranking'">
        <span class="menu-icon">🏆</span>
        <span>排行榜</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'recharge' }" @click="activeTab = 'recharge'">
        <span class="menu-icon">💳</span>
        <span>充值管理</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'orders' }" @click="activeTab = 'orders'; fetchRechargeOrders()">
        <span class="menu-icon">📝</span>
        <span>订单管理</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'lottery-types' }" @click="activeTab = 'lottery-types'">
        <span class="menu-icon">🎰</span>
        <span>抽奖类型</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'configs' }" @click="activeTab = 'configs'">
        <span class="menu-icon">⚙️</span>
        <span>系统配置</span>
      </div>
      <div 
        v-if="userStore.isSuperAdmin" 
        class="menu-item" 
        :class="{ active: activeTab === 'admin-users' }" 
        @click="activeTab = 'admin-users'"
      >
        <span class="menu-icon">👑</span>
        <span>管理员管理</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'grant-jackpot' }" @click="activeTab = 'grant-jackpot'">
        <span class="menu-icon">🎊</span>
        <span>设置大奖</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'promotion' }" @click="activeTab = 'promotion'">
        <span class="menu-icon">📢</span>
        <span>推广管理</span>
      </div>
      <div 
        v-if="userStore.isSuperAdmin" 
        class="menu-item" 
        :class="{ active: activeTab === 'all-admin-promotion' }" 
        @click="activeTab = 'all-admin-promotion'"
      >
        <span class="menu-icon">📊</span>
        <span>所有管理员推广</span>
      </div>
      <div class="menu-item" :class="{ active: activeTab === 'commission' }" @click="activeTab = 'commission'">
        <span class="menu-icon">💰</span>
        <span>佣金管理</span>
      </div>
    </div>
    
    <div class="main-content">
      <div v-if="activeTab === 'dashboard'" class="tab-content dashboard-tab">
        <Dashboard />
      </div>
      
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
                      v-if="editingUserId === user.id && canManageUser(user)"
                      class="action-btn save"
                      @click="saveUserPoints(user.id)"
                    >
                      保存
                    </button>
                    <button 
                      v-else-if="canManageUser(user)"
                      class="action-btn edit"
                      @click="startEditDiamonds(user)"
                    >
                      编辑钻石
                    </button>
                    <button 
                      v-if="canManageUser(user)"
                      class="action-btn toggle"
                      @click="toggleUserStatus(user)"
                    >
                      {{ user.is_active ? '禁用' : '启用' }}
                    </button>
                    <button 
                      v-if="user.id !== userStore.user?.id && userStore.isSuperAdmin"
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
        
        <div v-if="stockWarningPrizes.length > 0" class="stock-warning-bar">
          <span class="warning-icon">⚠️</span>
          <span class="warning-text">
            库存预警：以下奖品库存不足，请及时补货！
            <span class="warning-prizes">
              {{ stockWarningPrizes.map(p => `${p.emoji} ${p.name}(${p.quantity}件)`).join('、') }}
            </span>
          </span>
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
                <th>库存</th>
                <th>排序</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr 
                v-for="prize in prizes" 
                :key="prize.id"
                :class="{ 'stock-warning-row': isStockWarning(prize) }"
              >
                <td>{{ prize.id }}</td>
                <td>
                  <div class="prize-icon-wrapper">
                    <img v-if="prize.image" :src="prize.image" :alt="prize.name" class="prize-image" />
                    <span v-else class="prize-emoji">{{ prize.emoji }}</span>
                  </div>
                </td>
                <td>{{ prize.name }}</td>
                <td>
                  <span class="diamond-value" :class="{ 'jackpot': prize.value >= 10000 }">
                    💎 {{ prize.value.toLocaleString() }}
                  </span>
                </td>
                <td>{{ (prize.probability * 100).toFixed(1) }}%</td>
                <td>
                  <span 
                    class="stock-value" 
                    :class="{ 'warning': isStockWarning(prize) }"
                  >
                    {{ prize.quantity === -1 ? '∞ 无限' : prize.quantity.toLocaleString() }}
                  </span>
                </td>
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
                      v-if="userStore.isSuperAdmin"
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
                <th>用户</th>
                <th>抽奖类型</th>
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
                <td>
                  <span class="user-info-cell">
                    <span class="user-id">ID: {{ record.user_id }}</span>
                    <span v-if="record.user" class="user-name">{{ record.user.username }}</span>
                  </span>
                </td>
                <td>
                  <span class="lottery-type-badge">
                    {{ record.lottery_type_name || '默认' }}
                  </span>
                </td>
                <td>
                  <span class="prize-cell">
                    <span class="prize-emoji">{{ record.prize_emoji || '🎁' }}</span>
                    <span class="prize-name">{{ record.prize_name }}</span>
                  </span>
                </td>
                <td>{{ record.diamonds_spent.toLocaleString() }}</td>
                <td>
                  <span :class="{ 'positive': record.diamonds_earned > 0 }">
                    {{ record.diamonds_earned.toLocaleString() }}
                  </span>
                </td>
                <td>
                  <span class="status-badge" :class="record.is_exchanged ? 'exchanged' : 'not-exchanged'">
                    {{ record.is_exchanged ? '已兑换' : '未兑换' }}
                  </span>
                </td>
                <td>
                  <template v-if="record.exchange_order">
                    <span class="status-badge shipment-status" :class="getStatusBadgeClass(record.exchange_order.status)">
                      {{ getStatusLabel(record.exchange_order.status) }}
                    </span>
                  </template>
                  <template v-else>
                    <span class="status-badge shipment-status no-order">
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
                  <span class="prize-cell">
                    <span class="prize-emoji">{{ order.prize_emoji || '🎁' }}</span>
                    <span class="prize-name">{{ order.prize_name }}</span>
                  </span>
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
                  <span class="status-badge shipment-status" :class="getStatusBadgeClass(order.status)">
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
      
      <div v-if="activeTab === 'ranking'" class="tab-content">
        <h2 class="tab-title">🏆 排行榜</h2>
        
        <div class="ranking-tabs">
          <button 
            class="ranking-tab-btn" 
            :class="{ active: rankingActiveTab === 'overall' }"
            @click="rankingActiveTab = 'overall'"
          >
            综合排行
          </button>
          <button 
            v-for="lt in rankingLotteryTypes" 
            :key="lt.id"
            class="ranking-tab-btn" 
            :class="{ active: rankingActiveTab === lt.id }"
            @click="rankingActiveTab = lt.id"
          >
            {{ lt.name }}
          </button>
        </div>
        
        <div v-if="rankingActiveTab === 'overall'" class="ranking-content">
          <div class="ranking-section">
            <h3 class="section-title">🎯 抽奖次数排行</h3>
            <div class="ranking-list">
              <div v-if="overallCountRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in overallCountRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="user-id">ID: {{ item.user_id }}</span>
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
              <div v-if="overallValueRanking.length === 0" class="empty-ranking">
                暂无数据
              </div>
              <div 
                v-for="(item, index) in overallValueRanking" 
                :key="item.user_id"
                class="ranking-item"
                :class="getRankClass(index)"
              >
                <span class="rank-number" :class="getRankClass(index)">
                  {{ getRankIcon(index) }}
                </span>
                <div class="user-info">
                  <span class="user-id">ID: {{ item.user_id }}</span>
                  <span class="username">{{ item.username }}</span>
                </div>
                <span class="rank-value">
                  💎 {{ item.total_value?.toLocaleString() }}
                </span>
              </div>
            </div>
          </div>
        </div>
        
        <div v-else class="ranking-content">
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
                  <span class="user-id">ID: {{ item.user_id }}</span>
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
                  <span class="user-id">ID: {{ item.user_id }}</span>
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
      
      <div v-if="activeTab === 'recharge'" class="tab-content">
        <h2 class="tab-title">💳 充值管理</h2>
        
        <div class="search-bar">
          <input 
            v-model="rechargeStartDate" 
            type="date" 
            class="search-input"
            style="max-width: 150px;"
          />
          <span class="date-separator">至</span>
          <input 
            v-model="rechargeEndDate" 
            type="date" 
            class="search-input"
            style="max-width: 150px;"
          />
          <button class="search-btn" @click="fetchRechargeData">查询</button>
        </div>
        
        <div class="recharge-tabs">
          <div 
            class="recharge-tab-item" 
            :class="{ active: selectedRechargeTab === 'overview' }"
            @click="selectedRechargeTab = 'overview'; fetchRechargeOverview()"
          >
            📊 充值总览
          </div>
          <div 
            class="recharge-tab-item" 
            :class="{ active: selectedRechargeTab === 'users' }"
            @click="selectedRechargeTab = 'users'; fetchUserRechargeStats()"
          >
            👥 用户充值统计
          </div>
          <div 
            class="recharge-tab-item" 
            :class="{ active: selectedRechargeTab === 'orders' }"
            @click="selectedRechargeTab = 'orders'; fetchRechargeOrders()"
          >
            📋 充值订单
          </div>
          <div 
            class="recharge-tab-item" 
            :class="{ active: selectedRechargeTab === 'trend' }"
            @click="selectedRechargeTab = 'trend'; fetchRechargeTrend()"
          >
            📈 每日趋势
          </div>
        </div>
        
        <div v-if="selectedRechargeTab === 'overview'" class="recharge-overview">
          <div class="stats-cards" style="grid-template-columns: repeat(3, 1fr);">
            <div class="stat-card">
              <div class="stat-icon">💰</div>
              <div class="stat-info">
                <span class="stat-value">¥{{ rechargeOverview.total_amount.toLocaleString() }}</span>
                <span class="stat-label">总充值金额</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">💎</div>
              <div class="stat-info">
                <span class="stat-value">{{ rechargeOverview.total_diamonds.toLocaleString() }}</span>
                <span class="stat-label">总发放钻石</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">👥</div>
              <div class="stat-info">
                <span class="stat-value">{{ rechargeOverview.total_users }}</span>
                <span class="stat-label">充值用户数</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">📦</div>
              <div class="stat-info">
                <span class="stat-value">{{ rechargeOverview.total_paid_orders }}</span>
                <span class="stat-label">支付订单数</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">📊</div>
              <div class="stat-info">
                <span class="stat-value">¥{{ rechargeOverview.avg_amount_per_user.toLocaleString() }}</span>
                <span class="stat-label">人均充值</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">📈</div>
              <div class="stat-info">
                <span class="stat-value">¥{{ rechargeOverview.avg_amount_per_order.toLocaleString() }}</span>
                <span class="stat-label">平均订单金额</span>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="selectedRechargeTab === 'users'" class="recharge-users">
          <div class="search-bar">
            <input 
              v-model="rechargeSearch" 
              type="text" 
              class="search-input" 
              placeholder="搜索用户名或手机号..."
            />
            <button class="search-btn" @click="searchRechargeUsers">搜索</button>
          </div>
          
          <div class="table-container">
            <table class="data-table">
              <thead>
                <tr>
                  <th>用户ID</th>
                  <th>用户名</th>
                  <th>手机号</th>
                  <th>充值次数</th>
                  <th>充值金额</th>
                  <th>获得钻石</th>
                  <th>首次充值</th>
                  <th>最后充值</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="stat in rechargeUserStats" :key="stat.user_id" class="clickable-row">
                  <td>{{ stat.user_id }}</td>
                  <td>
                    <span class="user-link" @click.stop="viewUserRechargeRecords(stat)">{{ stat.username }}</span>
                  </td>
                  <td>{{ stat.phone }}</td>
                  <td>{{ stat.total_orders }}</td>
                  <td>
                    <span class="amount-positive">¥{{ stat.total_amount.toLocaleString() }}</span>
                  </td>
                  <td>💎 {{ stat.total_diamonds.toLocaleString() }}</td>
                  <td>{{ stat.first_order_at ? formatTime(stat.first_order_at) : '-' }}</td>
                  <td>{{ stat.last_order_at ? formatTime(stat.last_order_at) : '-' }}</td>
                  <td>
                    <button class="action-btn view" @click.stop="viewUserRechargeRecords(stat)">查看记录</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          
          <div v-if="rechargeUserStats.length === 0" class="empty-state">
            暂无用户充值数据
          </div>
          
          <div class="pagination">
            <button 
              @click="prevRechargePage" 
              :disabled="rechargePage <= 1"
              class="page-btn"
            >
              上一页
            </button>
            <span class="page-info">第 {{ rechargePage }} 页 / 共 {{ Math.ceil(rechargeTotal / rechargePageSize) || 1 }} 页</span>
            <button 
              @click="nextRechargePage"
              :disabled="rechargeUserStats.length < rechargePageSize"
              class="page-btn"
            >
              下一页
            </button>
          </div>
        </div>
        
        <div v-if="selectedRechargeTab === 'orders'" class="recharge-orders">
          <div v-if="filteredUserId" class="filter-info">
            <span class="filter-label">正在查看用户：</span>
            <span class="filter-value">{{ filteredUserName }}</span>
            <button class="clear-filter-btn" @click="clearFilteredUser">✕ 取消筛选</button>
          </div>
          
          <div class="search-bar">
            <select v-model="rechargeOrderStatus" class="filter-select" @change="fetchRechargeOrders">
              <option value="">全部状态</option>
              <option value="pending">待支付</option>
              <option value="paid">已支付</option>
              <option value="cancelled">已取消</option>
            </select>
          </div>
          
          <div class="table-container">
            <table class="data-table">
              <thead>
                <tr>
                  <th>订单号</th>
                  <th>用户ID</th>
                  <th>用户名</th>
                  <th>金额</th>
                  <th>钻石</th>
                  <th>状态</th>
                  <th>支付方式</th>
                  <th>创建时间</th>
                  <th>支付时间</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="order in rechargeOrders" :key="order.id">
                  <td><code class="order-no">{{ order.order_no }}</code></td>
                  <td>{{ order.user_id }}</td>
                  <td>{{ order.username || '-' }}</td>
                  <td>
                    <span class="amount-positive">¥{{ order.amount_yuan.toLocaleString() }}</span>
                  </td>
                  <td>💎 {{ order.diamonds.toLocaleString() }}</td>
                  <td>
                    <span class="status-badge" :class="getOrderStatusClass(order.status)">
                      {{ getOrderStatusText(order.status) }}
                    </span>
                  </td>
                  <td>{{ order.payment_method || '-' }}</td>
                  <td>{{ formatTime(order.created_at) }}</td>
                  <td>{{ order.paid_at ? formatTime(order.paid_at) : '-' }}</td>
                  <td>
                    <div class="action-buttons">
                      <button 
                        class="action-btn view" 
                        @click="viewOrderDetail(order)"
                      >
                        详情
                      </button>
                      <button 
                        v-if="order.status === 'paid'"
                        class="action-btn refund" 
                        @click="showRefundConfirm(order)"
                      >
                        退款
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          
          <div v-if="rechargeOrders.length === 0" class="empty-state">
            暂无充值订单数据
          </div>
          
          <div class="pagination">
            <button 
              @click="prevRechargeOrderPage" 
              :disabled="rechargeOrderPage <= 1"
              class="page-btn"
            >
              上一页
            </button>
            <span class="page-info">第 {{ rechargeOrderPage }} 页</span>
            <button 
              @click="nextRechargeOrderPage"
              :disabled="rechargeOrders.length < rechargeOrderPageSize"
              class="page-btn"
            >
              下一页
            </button>
          </div>
        </div>
        
        <div v-if="selectedRechargeTab === 'trend'" class="recharge-trend">
          <div class="search-bar">
            <select v-model="rechargeTrendDays" class="filter-select" @change="fetchRechargeTrend">
              <option :value="7">最近7天</option>
              <option :value="14">最近14天</option>
              <option :value="30">最近30天</option>
            </select>
          </div>
          
          <div class="trend-chart-container">
            <div class="trend-header">
              <h3 class="trend-title">📈 每日充值趋势</h3>
            </div>
            
            <div class="trend-chart">
              <div 
                v-for="item in rechargeTrend.daily" 
                :key="item.date" 
                class="trend-item"
              >
                <div class="trend-date">{{ formatDate(item.date) }}</div>
                <div class="trend-bars">
                  <div class="trend-bar-wrapper">
                    <div class="trend-bar-label">订单: {{ item.total_orders }}</div>
                    <div class="trend-bar">
                      <div 
                        class="trend-bar-fill orders"
                        :style="{ height: getTrendHeight(item.total_orders, 'orders') + '%' }"
                      ></div>
                    </div>
                  </div>
                  <div class="trend-bar-wrapper">
                    <div class="trend-bar-label">金额: ¥{{ item.total_amount }}</div>
                    <div class="trend-bar">
                      <div 
                        class="trend-bar-fill amount"
                        :style="{ height: getTrendHeight(item.total_amount, 'amount') + '%' }"
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div class="trend-summary">
              <div class="summary-item">
                <span class="summary-label">总订单:</span>
                <span class="summary-value">{{ totalTrendOrders }}</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">总金额:</span>
                <span class="summary-value">¥{{ totalTrendAmount.toLocaleString() }}</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">日均订单:</span>
                <span class="summary-value">{{ avgTrendOrders.toFixed(1) }}</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">日均金额:</span>
                <span class="summary-value">¥{{ avgTrendAmount.toFixed(0) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="activeTab === 'orders'" class="tab-content">
        <div class="tab-header">
          <h2 class="tab-title">📝 订单管理</h2>
        </div>
        
        <div v-if="filteredUserId" class="filter-info">
          <span class="filter-label">正在查看用户：</span>
          <span class="filter-value">{{ filteredUserName }}</span>
          <button class="clear-filter-btn" @click="clearFilteredUser">✕ 取消筛选</button>
        </div>
        
        <div class="search-bar">
          <select v-model="rechargeOrderStatus" class="filter-select" @change="fetchRechargeOrders">
            <option value="">全部状态</option>
            <option value="pending">待支付</option>
            <option value="paid">已支付</option>
            <option value="cancelled">已取消</option>
            <option value="refunded">已退款</option>
          </select>
        </div>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>订单号</th>
                <th>用户ID</th>
                <th>用户名</th>
                <th>金额</th>
                <th>钻石</th>
                <th>状态</th>
                <th>支付方式</th>
                <th>创建时间</th>
                <th>支付时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in rechargeOrders" :key="order.id">
                <td><code class="order-no">{{ order.order_no }}</code></td>
                <td>{{ order.user_id }}</td>
                <td>{{ order.username || '-' }}</td>
                <td>
                  <span class="amount-positive">¥{{ order.amount_yuan.toLocaleString() }}</span>
                </td>
                <td>💎 {{ order.diamonds.toLocaleString() }}</td>
                <td>
                  <span class="status-badge" :class="getOrderStatusClass(order.status)">
                    {{ getOrderStatusText(order.status) }}
                  </span>
                </td>
                <td>{{ order.payment_method || '-' }}</td>
                <td>{{ formatTime(order.created_at) }}</td>
                <td>{{ order.paid_at ? formatTime(order.paid_at) : '-' }}</td>
                <td>
                  <div class="action-buttons">
                    <button 
                      class="action-btn view" 
                      @click="viewOrderDetail(order)"
                    >
                      详情
                    </button>
                    <button 
                      v-if="order.status === 'paid'"
                      class="action-btn refund" 
                      @click="showRefundConfirm(order)"
                    >
                      退款
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="rechargeOrders.length === 0" class="empty-state">
          暂无订单数据
        </div>
        
        <div class="pagination">
          <button 
            @click="prevRechargeOrderPage" 
            :disabled="rechargeOrderPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">第 {{ rechargeOrderPage }} 页</span>
          <button 
            @click="nextRechargeOrderPage"
            :disabled="rechargeOrders.length < rechargeOrderPageSize"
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
                        :disabled="!canEditConfig(config)"
                        :class="{ disabled: !canEditConfig(config) }"
                        @click="startEditConfig(config)"
                      >
                        {{ canEditConfig(config) ? '编辑' : (isCriticalConfig(config.config_key) ? '关键配置' : '只读') }}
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
      
      <div v-if="activeTab === 'admin-users'" class="tab-content">
        <h2 class="tab-title">👑 管理员管理</h2>
        <p class="tab-subtitle">超级管理员可以管理其他管理员账号</p>
        
        <div class="admin-info-card">
          <div class="info-row">
            <span class="info-label">当前登录：</span>
            <span class="info-value">{{ userStore.user?.username }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">角色：</span>
            <span class="info-value super-admin">超级管理员</span>
          </div>
        </div>
        
        <h3 class="section-title">📋 管理员列表</h3>
        
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>用户ID</th>
                <th>用户名</th>
                <th>手机号</th>
                <th>钻石</th>
                <th>角色</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in allAdminUsers" :key="user.id">
                <td>{{ user.id }}</td>
                <td>{{ user.username }}</td>
                <td>{{ user.phone }}</td>
                <td>💎 {{ user.diamonds.toLocaleString() }}</td>
                <td>
                  <span class="role-badge" :class="user.is_super_admin ? 'super' : 'normal'">
                    {{ user.is_super_admin ? '超级管理员' : '管理员' }}
                  </span>
                </td>
                <td>
                  <span class="status-badge" :class="user.is_active ? 'active' : 'inactive'">
                    {{ user.is_active ? '正常' : '禁用' }}
                  </span>
                </td>
                <td>
                  <template v-if="user.is_super_admin">
                    <span class="text-muted">不可操作</span>
                  </template>
                  <template v-else>
                    <button 
                      class="action-btn revoke" 
                      @click="revokeAdmin(user)"
                    >
                      取消管理员
                    </button>
                  </template>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <div v-if="allAdminUsers.length === 0" class="empty-state">
          暂无其他管理员
        </div>
        
        <h3 class="section-title">➕ 添加管理员</h3>
        <p class="form-hint">搜索用户并设置为管理员</p>
        
        <div class="admin-form">
          <div class="form-group">
            <label class="form-label">搜索用户</label>
            <div class="user-select-wrapper">
              <input 
                v-model="newAdminSearch" 
                type="text" 
                class="search-input" 
                placeholder="输入用户名或手机号搜索..."
                @input="searchUsersForAdmin"
              />
              <div v-if="newAdminOptions.length > 0" class="user-dropdown">
                <div 
                  v-for="user in newAdminOptions" 
                  :key="user.id"
                  class="user-option"
                  @click="selectNewAdmin(user)"
                >
                  <span class="user-name">{{ user.username }}</span>
                  <span class="user-phone">{{ user.phone }}</span>
                  <span class="user-admin" :class="user.is_admin ? 'yes' : 'no'">
                    {{ user.is_admin ? '已是管理员' : '普通用户' }}
                  </span>
                </div>
              </div>
            </div>
            <div v-if="selectedNewAdmin" class="selected-user">
              <span class="user-avatar">{{ selectedNewAdmin.username?.charAt(0)?.toUpperCase() }}</span>
              <div class="user-info">
                <span class="user-name">{{ selectedNewAdmin.username }}</span>
                <span class="user-phone">{{ selectedNewAdmin.phone }}</span>
              </div>
              <button @click="clearSelectedAdmin" class="clear-btn">✕</button>
            </div>
          </div>
          
          <button 
            @click="setAdmin" 
            :disabled="!selectedNewAdmin || selectedNewAdmin.is_admin"
            class="grant-admin-btn"
          >
            <span v-if="selectedNewAdmin?.is_admin">该用户已是管理员</span>
            <span v-else>🎖️ 设为管理员</span>
          </button>
        </div>
      </div>
      
      <div v-if="activeTab === 'grant-jackpot'" class="tab-content">
        <h2 class="tab-title">🎊 设置大奖</h2>
        <p class="tab-subtitle">为指定用户手动设置大奖，无需消耗钻石</p>
        
        <div class="grant-form">
          <div class="form-group">
            <label class="form-label">选择用户</label>
            <div class="user-select-wrapper">
              <input 
                v-model="grantUserSearch" 
                type="text" 
                class="search-input" 
                placeholder="搜索用户名或手机号..."
                @input="searchGrantUsers"
              />
              <div v-if="grantUserOptions.length > 0" class="user-dropdown">
                <div 
                  v-for="user in grantUserOptions" 
                  :key="user.id"
                  class="user-option"
                  @click="selectGrantUser(user)"
                >
                  <span class="user-name">{{ user.username }}</span>
                  <span class="user-phone">{{ user.phone }}</span>
                  <span class="user-diamonds">💎 {{ user.diamonds }}</span>
                </div>
              </div>
            </div>
            <div v-if="selectedGrantUser" class="selected-user">
              <span class="user-avatar">{{ selectedGrantUser.username?.charAt(0)?.toUpperCase() }}</span>
              <div class="user-info">
                <span class="user-name">{{ selectedGrantUser.username }}</span>
                <span class="user-phone">{{ selectedGrantUser.phone }}</span>
              </div>
              <button @click="clearSelectedUser" class="clear-btn">✕</button>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">选择奖品</label>
            <select v-model="selectedGrantPrizeId" class="form-select">
              <option :value="0">请选择奖品</option>
              <option 
                v-for="prize in prizes.filter(p => p.is_active)" 
                :key="prize.id" 
                :value="prize.id"
              >
                {{ prize.emoji }} {{ prize.name }} (💎 {{ prize.value }})
              </option>
            </select>
          </div>
          
          <div class="form-group">
            <label class="form-label">选择抽奖类型 (可选)</label>
            <select v-model="selectedGrantLotteryTypeId" class="form-select">
              <option :value="0">默认抽奖</option>
              <option 
                v-for="type in lotteryTypes.filter(t => t.is_active)" 
                :key="type.id" 
                :value="type.id"
              >
                {{ type.name }}
              </option>
            </select>
          </div>
          
          <div v-if="selectedGrantUser && selectedGrantPrizeId > 0" class="grant-preview">
            <h4 class="preview-title">预览</h4>
            <div class="preview-content">
              <div class="preview-item">
                <span class="preview-label">用户:</span>
                <span class="preview-value">{{ selectedGrantUser.username }}</span>
              </div>
              <div class="preview-item">
                <span class="preview-label">奖品:</span>
                <span class="preview-value">
                  {{ selectedGrantPrize?.emoji }} {{ selectedGrantPrize?.name }}
                </span>
              </div>
              <div v-if="selectedGrantLotteryTypeId > 0" class="preview-item">
                <span class="preview-label">抽奖类型:</span>
                <span class="preview-value">{{ selectedGrantLotteryType?.name }}</span>
              </div>
            </div>
          </div>
          
          <button 
            @click="handleGrantJackpot" 
            :disabled="!selectedGrantUser || selectedGrantPrizeId <= 0 || isGranting"
            class="grant-btn"
          >
            <span v-if="isGranting">设置中...</span>
            <span v-else>🎊 确认设置大奖</span>
          </button>
        </div>
      </div>
      
      <div v-if="activeTab === 'promotion'" class="tab-content">
        <h2 class="tab-title">📢 推广管理</h2>
        <p class="tab-subtitle">生成专属邀请链接，邀请用户注册获得推广收益</p>
        
        <div class="invite-card">
          <div class="invite-header">
            <h3>我的邀请码</h3>
          </div>
          <div class="invite-code-section">
            <div class="invite-code-display">
              <span class="invite-code">{{ inviteCode || '生成中...' }}</span>
              <button 
                v-if="inviteCode" 
                @click="copyInviteCode" 
                class="copy-btn small"
              >
                复制
              </button>
            </div>
          </div>
        </div>
        
        <div class="invite-card">
          <div class="invite-header">
            <h3>邀请链接</h3>
          </div>
          <div class="invite-link-section">
            <div class="invite-link-display">
              <input 
                type="text" 
                :value="inviteLink" 
                readonly 
                class="link-input"
                placeholder="生成中..."
              />
              <div class="link-actions">
                <button 
                  v-if="inviteLink" 
                  @click="copyInviteLink" 
                  class="copy-btn"
                >
                  复制链接
                </button>
                <button 
                  v-if="inviteLink" 
                  @click="showQrCode" 
                  class="qrcode-btn"
                >
                  二维码
                </button>
              </div>
            </div>
          </div>
        </div>
        
        <div class="invite-stats">
          <div class="stat-item">
            <span class="stat-value">{{ totalInvitees }}</span>
            <span class="stat-label">邀请用户数</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ activeInvitees }}</span>
            <span class="stat-label">活跃用户数</span>
          </div>
        </div>
        
        <div class="invite-list-section">
          <h3 class="section-title">邀请用户列表</h3>
          
          <table v-if="invitees.length > 0" class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>用户名</th>
                <th>手机号</th>
                <th>状态</th>
                <th>注册时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="invitee in invitees" :key="invitee.id">
                <td>{{ invitee.id }}</td>
                <td>{{ invitee.username }}</td>
                <td>{{ invitee.phone }}</td>
                <td>
                  <span class="status-badge" :class="invitee.is_active ? 'active' : 'inactive'">
                    {{ invitee.is_active ? '正常' : '禁用' }}
                  </span>
                </td>
                <td>{{ formatTime(invitee.created_at) }}</td>
              </tr>
            </tbody>
          </table>
          
          <div v-else class="empty-state">
            暂无邀请用户
          </div>
          
          <div v-if="invitees.length > 0" class="pagination">
            <button 
              @click="prevInviteePage" 
              :disabled="inviteePage <= 1"
              class="page-btn"
            >
              上一页
            </button>
            <span class="page-info">第 {{ inviteePage }} 页</span>
            <button 
              @click="nextInviteePage"
              class="page-btn"
            >
              下一页
            </button>
          </div>
        </div>
      </div>
      
      <div v-if="activeTab === 'all-admin-promotion'" class="tab-content">
        <h2 class="tab-title">📊 所有管理员推广数据</h2>
        <p class="tab-subtitle">查看所有管理员的推广统计数据</p>
        
        <table v-if="allAdminPromotionStats.length > 0" class="data-table">
          <thead>
            <tr>
              <th>管理员ID</th>
              <th>用户名</th>
              <th>邀请码</th>
              <th>邀请用户数</th>
              <th>充值订单数</th>
              <th>充值总金额</th>
              <th>佣金总金额</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="stat in allAdminPromotionStats" :key="stat.admin_id">
              <td>{{ stat.admin_id }}</td>
              <td>{{ stat.username }}</td>
              <td><span class="highlight">{{ stat.invite_code || '暂无' }}</span></td>
              <td>{{ stat.total_invitees }}</td>
              <td>{{ stat.paid_orders_count }}</td>
              <td>¥{{ stat.total_recharge_amount.toLocaleString() }}</td>
              <td class="commission-amount">¥{{ stat.total_commission.toFixed(2) }}</td>
              <td>
                <span class="status-badge" :class="stat.is_active ? 'active' : 'inactive'">
                  {{ stat.is_active ? '正常' : '禁用' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
        
        <div v-else class="empty-state">
          暂无数据
        </div>
        
        <div v-if="allAdminPromotionStats.length > 0" class="pagination">
          <button 
            @click="prevAllAdminPromotionPage" 
            :disabled="allAdminPromotionPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">第 {{ allAdminPromotionPage }} 页</span>
          <button 
            @click="nextAllAdminPromotionPage"
            class="page-btn"
          >
            下一页
          </button>
        </div>
      </div>
      
      <div v-if="activeTab === 'commission'" class="tab-content">
        <h2 class="tab-title">💰 佣金管理</h2>
        <p class="tab-subtitle">管理佣金比例和查看佣金记录</p>
        
        <div v-if="userStore.isSuperAdmin" class="invite-card">
          <div class="invite-header">
            <h3>佣金比例设置</h3>
            <span class="form-hint">只有超级管理员可以修改佣金比例</span>
          </div>
          <div class="commission-rate-section">
            <div class="commission-rate-form">
              <div class="rate-input-group">
                <label class="form-label">佣金比例 (0-1)</label>
                <div class="rate-input-wrapper">
                  <input 
                    type="number" 
                    v-model="commissionRate" 
                    step="0.01"
                    min="0"
                    max="1"
                    class="form-input rate-input"
                    placeholder="例如: 0.05 表示 5%"
                  />
                  <span class="rate-percent">{{ (parseFloat(commissionRate) * 100).toFixed(1) }}%</span>
                </div>
              </div>
              <div class="rate-hint">
                <p>佣金按用户充值金额的比例计算。例如：比例为 0.05 时，用户充值 100 元，邀请人获得 5 元佣金。</p>
              </div>
              <button 
                @click="saveCommissionRate" 
                :disabled="commissionRateLoading"
                class="copy-btn"
              >
                {{ commissionRateLoading ? '保存中...' : '保存比例' }}
              </button>
            </div>
          </div>
        </div>
        
        <div class="invite-stats">
          <div class="stat-item">
            <span class="stat-value">¥{{ commissionStats.total_commission.toFixed(2) }}</span>
            <span class="stat-label">累计佣金</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ commissionStats.total_orders }}</span>
            <span class="stat-label">佣金订单数</span>
          </div>
        </div>
        
        <div class="invite-list-section">
          <h3 class="section-title">佣金记录</h3>
          
          <table v-if="commissionList.length > 0" class="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>被邀请用户</th>
                <th>充值金额</th>
                <th>佣金比例</th>
                <th>佣金金额</th>
                <th>说明</th>
                <th>时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="comm in commissionList" :key="comm.id">
                <td>{{ comm.id }}</td>
                <td>{{ comm.invitee_username || '未知' }}</td>
                <td>¥{{ comm.amount_yuan }}</td>
                <td>{{ (comm.commission_rate * 100).toFixed(1) }}%</td>
                <td class="commission-amount">+¥{{ comm.commission_amount.toFixed(2) }}</td>
                <td class="description-cell">{{ comm.description }}</td>
                <td>{{ formatTime(comm.created_at) }}</td>
              </tr>
            </tbody>
          </table>
          
          <div v-else class="empty-state">
            暂无佣金记录
          </div>
          
          <div v-if="commissionList.length > 0" class="pagination">
            <button 
              @click="prevCommissionPage" 
              :disabled="commissionPage <= 1"
              class="page-btn"
            >
              上一页
            </button>
            <span class="page-info">第 {{ commissionPage }} 页</span>
            <button 
              @click="nextCommissionPage"
              class="page-btn"
            >
              下一页
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showQrCodeModal" class="modal-overlay" @click="closeQrCodeModal">
      <div class="modal-content qrcode-modal" @click.stop>
        <h3 class="modal-title">邀请二维码</h3>
        <p class="qrcode-hint">扫描二维码即可注册</p>
        <div class="qrcode-container">
          <img v-if="qrCodeUrl" :src="qrCodeUrl" alt="邀请二维码" class="qrcode-image" />
          <div v-else class="qrcode-loading">加载中...</div>
        </div>
        <div class="qrcode-info">
          <p>邀请码: <span class="highlight">{{ inviteCode }}</span></p>
        </div>
        <button @click="closeQrCodeModal" class="cancel-btn">
          关闭
        </button>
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
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">奖品图片 (优先展示，可选)</label>
            <div class="image-upload-wrapper">
              <div v-if="prizeForm.image" class="image-preview">
                <img :src="prizeForm.image" alt="预览" class="preview-image" />
                <button type="button" class="remove-image-btn" @click="clearPrizeImage">✕</button>
              </div>
              <label v-else class="image-upload-label">
                <input 
                  type="file" 
                  accept="image/*" 
                  class="image-input"
                  @change="handlePrizeImageUpload"
                />
                <div class="upload-placeholder">
                  <span class="upload-icon">📷</span>
                  <span class="upload-text">点击或拖拽上传图片</span>
                </div>
              </label>
            </div>
            <p class="form-hint">图片会优先展示，没有图片时显示 emoji 图标</p>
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
            <label class="form-label">库存数量</label>
            <select v-model.number="prizeForm.quantity" class="form-select">
              <option :value="-1">无限库存</option>
              <option :value="10">10件</option>
              <option :value="20">20件</option>
              <option :value="50">50件</option>
              <option :value="100">100件</option>
              <option :value="200">200件</option>
              <option :value="500">500件</option>
            </select>
            <input 
              v-if="prizeForm.quantity !== -1"
              v-model.number="prizeForm.quantity"
              type="number" 
              class="form-input" 
              min="0"
              placeholder="或手动输入库存数量"
              style="margin-top: 10px;"
            />
            <p class="form-hint">无限库存表示该奖品不会被抽完，库存数量会在用户中奖时自动减少</p>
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
    
    <div v-if="showOrderDetailModal" class="modal-overlay" @click="hideOrderDetailModal">
      <div class="modal-content order-detail-modal" @click.stop>
        <h3 class="modal-title">📋 订单详情</h3>
        
        <div v-if="selectedOrder" class="order-detail-content">
          <div class="detail-section">
            <h4 class="detail-title">基本信息</h4>
            <div class="detail-list">
              <div class="detail-item">
                <span class="detail-label">订单号:</span>
                <span class="detail-value order-no">{{ selectedOrder.order_no }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">用户ID:</span>
                <span class="detail-value">{{ selectedOrder.user_id }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">用户名:</span>
                <span class="detail-value">{{ selectedOrder.username || '-' }}</span>
              </div>
            </div>
          </div>
          
          <div class="detail-section">
            <h4 class="detail-title">订单信息</h4>
            <div class="detail-list">
              <div class="detail-item">
                <span class="detail-label">订单金额:</span>
                <span class="detail-value amount-positive">¥{{ selectedOrder.amount_yuan.toLocaleString() }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">获得钻石:</span>
                <span class="detail-value">💎 {{ selectedOrder.diamonds.toLocaleString() }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">订单状态:</span>
                <span class="status-badge" :class="getOrderStatusClass(selectedOrder.status)">
                  {{ getOrderStatusText(selectedOrder.status) }}
                </span>
              </div>
              <div class="detail-item">
                <span class="detail-label">支付方式:</span>
                <span class="detail-value">{{ selectedOrder.payment_method || '-' }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">交易ID:</span>
                <span class="detail-value">{{ selectedOrder.transaction_id || '-' }}</span>
              </div>
            </div>
          </div>
          
          <div class="detail-section">
            <h4 class="detail-title">时间信息</h4>
            <div class="detail-list">
              <div class="detail-item">
                <span class="detail-label">创建时间:</span>
                <span class="detail-value">{{ formatTime(selectedOrder.created_at) }}</span>
              </div>
              <div class="detail-item" v-if="selectedOrder.paid_at">
                <span class="detail-label">支付时间:</span>
                <span class="detail-value">{{ formatTime(selectedOrder.paid_at) }}</span>
              </div>
              <div class="detail-item" v-if="selectedOrder.cancelled_at">
                <span class="detail-label">取消/退款时间:</span>
                <span class="detail-value">{{ formatTime(selectedOrder.cancelled_at) }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">更新时间:</span>
                <span class="detail-value">{{ formatTime(selectedOrder.updated_at) }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="modal-actions">
          <button v-if="selectedOrder?.status === 'paid'" type="button" class="action-btn refund" @click="() => { hideOrderDetailModal(); showRefundConfirm(selectedOrder!); }">
            申请退款
          </button>
          <button type="button" class="cancel-btn" @click="hideOrderDetailModal">
            关闭
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showRefundConfirmModal" class="modal-overlay" @click="hideRefundConfirmModal">
      <div class="modal-content refund-modal" @click.stop>
        <h3 class="modal-title">⚠️ 确认退款</h3>
        
        <div v-if="selectedOrder" class="refund-warning">
          <p class="warning-text">退款后将从用户账户中扣除相应的钻石，请谨慎操作！</p>
          
          <div class="refund-info">
            <div class="info-row">
              <span class="info-label">订单号:</span>
              <span class="info-value order-no">{{ selectedOrder.order_no }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">订单金额:</span>
              <span class="info-value amount-positive">¥{{ selectedOrder.amount_yuan.toLocaleString() }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">需扣除钻石:</span>
              <span class="info-value refund-highlight">💎 {{ selectedOrder.diamonds.toLocaleString() }}</span>
            </div>
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label">退款原因 (可选)</label>
          <textarea 
            v-model="refundReason"
            class="form-textarea"
            placeholder="请输入退款原因..."
            rows="3"
          ></textarea>
        </div>
        
        <div class="modal-actions">
          <button type="button" class="submit-btn danger" @click="handleRefund" :disabled="isRefunding">
            <span v-if="!isRefunding">确认退款</span>
            <span v-else>退款中...</span>
          </button>
          <button type="button" class="cancel-btn" @click="hideRefundConfirmModal">
            取消
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showShipmentDetailModal" class="modal-overlay" @click.self="closeShipmentDetail">
      <div class="modal-content shipment-detail-modal" @click.stop>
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
                  <span class="status-badge shipment-status" :class="getStatusBadgeClass(selectedShipmentOrder.status)">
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
      <div class="modal-content shipment-edit-modal" @click.stop>
        <h3 class="modal-title">
          {{ editingShipmentOrder?.status === 'pending' ? '📦 发货' : '✏️ 编辑订单' }}
        </h3>
        
        <form @submit.prevent="saveShipmentEdit" class="shipment-edit-form">
          <div class="form-group">
            <label class="form-label">当前状态</label>
            <div class="status-display">
              <span 
                class="status-badge shipment-status" 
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
import { ref, watch, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { 
  User, Prize, LotteryRecord, LotteryStats, SystemConfig, LotteryType, 
  PaginatedResponse, RechargeOverview, UserRechargeStats, TrendStats, Order,
  PrizeExchangeOrder, PrizeExchangeStatus, PrizeExchangeUpdate
} from '../types'
import api from '../api'
import Dashboard from '../components/Dashboard.vue'

const router = useRouter()
const userStore = useUserStore()

const CRITICAL_CONFIGS = [
  'diamonds.exchange_rate',
  'commission.rate',
]

const isCriticalConfig = (configKey: string) => {
  return CRITICAL_CONFIGS.includes(configKey)
}

const canEditConfig = (config: SystemConfig) => {
  if (!config.is_editable) return false
  if (isCriticalConfig(config.config_key) && !userStore.isSuperAdmin) return false
  return true
}

const canManageUser = (targetUser: User) => {
  if (userStore.isSuperAdmin) {
    return true
  }
  if (targetUser.is_super_admin) {
    return false
  }
  if (targetUser.is_admin) {
    return false
  }
  return true
}

const activeTab = ref<'stats' | 'dashboard' | 'users' | 'prizes' | 'records' | 'shipments' | 'ranking' | 'recharge' | 'orders' | 'lottery-types' | 'configs' | 'grant-jackpot' | 'admin-users' | 'promotion' | 'all-admin-promotion' | 'commission'>('dashboard')

interface RankingUser {
  user_id: number
  username: string
  nickname: string | null
  avatar: string | null
  total_count?: number
  total_value?: number
}

const rankingActiveTab = ref<'overall' | number>('overall')
const rankingLotteryTypes = ref<{ id: number; name: string }[]>([])
const overallCountRanking = ref<RankingUser[]>([])
const overallValueRanking = ref<RankingUser[]>([])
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

const fetchOverallRanking = async () => {
  try {
    const [countResponse, valueResponse] = await Promise.all([
      api.get('/ranking/lottery-count', {
        params: { days: 7, limit: 20 }
      }),
      api.get('/ranking/prize-value', {
        params: { days: 7, limit: 20 }
      })
    ])
    
    if (countResponse.data.success) {
      overallCountRanking.value = countResponse.data.data.list || []
    }
    if (valueResponse.data.success) {
      overallValueRanking.value = valueResponse.data.data.list || []
    }
  } catch (err) {
    console.error('Failed to fetch overall ranking:', err)
  }
}

const fetchTypeRanking = async (typeId: number) => {
  try {
    const [countResponse, valueResponse] = await Promise.all([
      api.get('/ranking/lottery-count', {
        params: { lottery_type_id: typeId, days: 7, limit: 20 }
      }),
      api.get('/ranking/prize-value', {
        params: { lottery_type_id: typeId, days: 7, limit: 20 }
      })
    ])
    
    if (countResponse.data.success) {
      typeCountRanking.value = countResponse.data.data.list || []
    }
    if (valueResponse.data.success) {
      typeValueRanking.value = valueResponse.data.data.list || []
    }
  } catch (err) {
    console.error('Failed to fetch type ranking:', err)
  }
}

const fetchRankingLotteryTypes = async () => {
  try {
    const response = await api.get('/lottery-types/all')
    rankingLotteryTypes.value = response.data.map((lt: any) => ({
      id: lt.id,
      name: lt.name
    }))
  } catch (err) {
    console.error('Failed to fetch lottery types:', err)
  }
}

watch(rankingActiveTab, (newTab) => {
  if (newTab === 'overall') {
    fetchOverallRanking()
  } else if (typeof newTab === 'number') {
    fetchTypeRanking(newTab)
  }
})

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

const inviteCode = ref<string>('')
const inviteLink = ref<string>('')
const totalInvitees = ref(0)
const activeInvitees = ref(0)
const invitees = ref<any[]>([])
const inviteePage = ref(1)
const inviteePageSize = ref(10)
const qrCodeUrl = ref<string>('')
const showQrCodeModal = ref(false)

const allAdminPromotionStats = ref<any[]>([])
const allAdminPromotionPage = ref(1)
const allAdminPromotionPageSize = ref(10)
const allAdminPromotionTotal = ref(0)

const commissionRate = ref<string>('0.00')
const commissionRateLoading = ref(false)
const commissionStats = ref({
  total_commission: 0,
  total_orders: 0
})
const commissionList = ref<any[]>([])
const commissionPage = ref(1)
const commissionPageSize = ref(10)
const commissionTotal = ref(0)

const STOCK_WARNING_THRESHOLD = 10

const prizes = ref<Prize[]>([])
const showAddPrizeModal = ref(false)
const showEditPrizeModal = ref(false)
const editingPrizeId = ref<number | null>(null)
const prizeForm = ref({
  name: '',
  emoji: '🎁',
  image: null as string | null,
  description: null as string | null,
  probability: 0.1,
  quantity: -1,
  sort_order: 0,
  is_active: true,
  prize_type: 'normal',
  value: 0
})

const isStockWarning = (prize: Prize) => {
  return prize.is_active && prize.quantity !== -1 && prize.quantity <= STOCK_WARNING_THRESHOLD
}

const stockWarningPrizes = computed(() => {
  return prizes.value.filter(isStockWarning).sort((a, b) => a.quantity - b.quantity)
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
    pending: 'shipment-pending',
    shipped: 'shipment-shipped',
    received: 'shipment-received'
  }
  return classes[status] || 'shipment-pending'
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
      fetchRecords()
    }
  } catch (err: any) {
    console.error('Failed to save shipment:', err)
    alert(err.response?.data?.detail || '保存失败')
  }
}

const grantUserSearch = ref('')
const grantUserOptions = ref<User[]>([])
const selectedGrantUser = ref<User | null>(null)
const selectedGrantPrizeId = ref(0)
const selectedGrantLotteryTypeId = ref(0)
const isGranting = ref(false)

const newAdminSearch = ref('')
const newAdminOptions = ref<User[]>([])
const selectedNewAdmin = ref<User | null>(null)
let adminSearchDebounceTimer: ReturnType<typeof setTimeout> | null = null

const allAdminUsers = computed(() => {
  return users.value.filter(u => u.is_admin)
})

const selectedGrantPrize = computed(() => {
  return prizes.value.find(p => p.id === selectedGrantPrizeId.value) || null
})

const selectedGrantLotteryType = computed(() => {
  return lotteryTypes.value.find(t => t.id === selectedGrantLotteryTypeId.value) || null
})

let grantSearchDebounceTimer: ReturnType<typeof setTimeout> | null = null

const rechargeOverview = ref<RechargeOverview>({
  total_orders: 0,
  total_paid_orders: 0,
  total_amount: 0,
  total_diamonds: 0,
  total_users: 0,
  avg_amount_per_user: 0,
  avg_amount_per_order: 0
})

const rechargeUserStats = ref<UserRechargeStats[]>([])
const rechargePage = ref(1)
const rechargePageSize = 10
const rechargeSearch = ref('')
const rechargeStartDate = ref('')
const rechargeEndDate = ref('')
const rechargeTotal = ref(0)

const rechargeTrend = ref<TrendStats>({ daily: [] })
const rechargeTrendDays = ref(7)

const selectedRechargeTab = ref<'overview' | 'users' | 'orders' | 'trend'>('overview')
const rechargeOrders = ref<Order[]>([])
const rechargeOrderPage = ref(1)
const rechargeOrderPageSize = 10
const rechargeOrderTotal = ref(0)
const rechargeOrderStatus = ref<string>('')
const filteredUserId = ref<number | null>(null)
const filteredUserName = ref<string>('')

const selectedOrder = ref<Order | null>(null)
const showOrderDetailModal = ref(false)
const showRefundConfirmModal = ref(false)
const refundReason = ref('')
const isRefunding = ref(false)

const viewOrderDetail = (order: Order) => {
  selectedOrder.value = order
  showOrderDetailModal.value = true
}

const showRefundConfirm = (order: Order) => {
  selectedOrder.value = order
  refundReason.value = ''
  showRefundConfirmModal.value = true
}

const hideOrderDetailModal = () => {
  showOrderDetailModal.value = false
  selectedOrder.value = null
}

const hideRefundConfirmModal = () => {
  showRefundConfirmModal.value = false
  selectedOrder.value = null
  refundReason.value = ''
}

const handleRefund = async () => {
  if (!selectedOrder.value) return
  
  isRefunding.value = true
  
  try {
    const response = await api.post(`/system/orders/${selectedOrder.value.id}/refund`, {
      reason: refundReason.value
    })
    
    if (response.data.success) {
      alert('退款成功！已从用户账户扣除相应钻石')
      hideRefundConfirmModal()
      fetchRechargeOrders()
    }
  } catch (err: any) {
    alert(err.response?.data?.detail || '退款失败')
  } finally {
    isRefunding.value = false
  }
}

const searchGrantUsers = () => {
  if (grantSearchDebounceTimer) {
    clearTimeout(grantSearchDebounceTimer)
  }
  
  grantSearchDebounceTimer = setTimeout(async () => {
    if (!grantUserSearch.value || grantUserSearch.value.length < 1) {
      grantUserOptions.value = []
      return
    }
    
    try {
      const params: any = {
        page: 1,
        page_size: 10,
        search: grantUserSearch.value
      }
      
      const response = await api.get<PaginatedResponse<User>>('/users/', { params })
      grantUserOptions.value = response.data.data
    } catch (err) {
      console.error('Failed to search users:', err)
      grantUserOptions.value = []
    }
  }, 300)
}

const selectGrantUser = (user: User) => {
  selectedGrantUser.value = user
  grantUserOptions.value = []
  grantUserSearch.value = ''
}

const clearSelectedUser = () => {
  selectedGrantUser.value = null
}

const handleGrantJackpot = async () => {
  if (!selectedGrantUser.value || selectedGrantPrizeId.value <= 0) {
    alert('请选择用户和奖品')
    return
  }
  
  isGranting.value = true
  
  try {
    const payload: any = {
      user_id: selectedGrantUser.value.id,
      prize_id: selectedGrantPrizeId.value
    }
    
    if (selectedGrantLotteryTypeId.value > 0) {
      payload.lottery_type_id = selectedGrantLotteryTypeId.value
    }
    
    const response = await api.post('/lottery/admin-grant-jackpot', payload)
    
    alert(`设置成功！已为用户 ${selectedGrantUser.value.username} 设置大奖：${selectedGrantPrize.value?.name}`)
    
    selectedGrantUser.value = null
    selectedGrantPrizeId.value = 0
    selectedGrantLotteryTypeId.value = 0
    
    fetchStats()
  } catch (err: any) {
    alert(err.response?.data?.detail || '设置失败')
  } finally {
    isGranting.value = false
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

const fetchInviteStats = async () => {
  try {
    const response = await api.get('/invite/stats')
    if (response.data.success) {
      inviteCode.value = response.data.data.invite_code
      inviteLink.value = response.data.data.invite_link
      totalInvitees.value = response.data.data.total_invitees
      activeInvitees.value = response.data.data.active_invitees
    }
  } catch (err) {
    console.error('Failed to fetch invite stats:', err)
  }
}

const fetchInvitees = async () => {
  try {
    const params = {
      page: inviteePage.value,
      page_size: inviteePageSize.value
    }
    const response = await api.get('/invite/invitees', { params })
    invitees.value = response.data.data
  } catch (err) {
    console.error('Failed to fetch invitees:', err)
  }
}

const showQrCode = async () => {
  try {
    const response = await api.get('/invite/qrcode', {
      responseType: 'blob'
    })
    const url = URL.createObjectURL(response.data)
    qrCodeUrl.value = url
    showQrCodeModal.value = true
  } catch (err) {
    console.error('Failed to fetch QR code:', err)
    alert('获取二维码失败')
  }
}

const closeQrCodeModal = () => {
  showQrCodeModal.value = false
  if (qrCodeUrl.value) {
    URL.revokeObjectURL(qrCodeUrl.value)
    qrCodeUrl.value = ''
  }
}

const copyInviteLink = () => {
  if (!inviteLink.value) return
  navigator.clipboard.writeText(inviteLink.value).then(() => {
    alert('链接已复制到剪贴板！')
  }).catch(() => {
    alert('复制失败，请手动复制')
  })
}

const copyInviteCode = () => {
  if (!inviteCode.value) return
  navigator.clipboard.writeText(inviteCode.value).then(() => {
    alert('邀请码已复制到剪贴板！')
  }).catch(() => {
    alert('复制失败，请手动复制')
  })
}

const prevInviteePage = () => {
  if (inviteePage.value > 1) {
    inviteePage.value--
    fetchInvitees()
  }
}

const nextInviteePage = () => {
  inviteePage.value++
  fetchInvitees()
}

const fetchAllAdminPromotionStats = async () => {
  try {
    const params = {
      page: allAdminPromotionPage.value,
      page_size: allAdminPromotionPageSize.value
    }
    const response = await api.get('/invite/admin-stats', { params })
    allAdminPromotionStats.value = response.data.data
    allAdminPromotionTotal.value = response.data.total
  } catch (err) {
    console.error('Failed to fetch all admin promotion stats:', err)
  }
}

const prevAllAdminPromotionPage = () => {
  if (allAdminPromotionPage.value > 1) {
    allAdminPromotionPage.value--
    fetchAllAdminPromotionStats()
  }
}

const nextAllAdminPromotionPage = () => {
  allAdminPromotionPage.value++
  fetchAllAdminPromotionStats()
}

const fetchCommissionRate = async () => {
  try {
    const response = await api.get('/system/configs/commission.rate')
    commissionRate.value = response.data.config_value
  } catch (err: any) {
    if (err.response?.status === 404) {
      commissionRate.value = '0.00'
    } else {
      console.error('Failed to fetch commission rate:', err)
      commissionRate.value = '0.00'
    }
  }
}

const saveCommissionRate = async () => {
  if (!userStore.isSuperAdmin) {
    alert('只有超级管理员可以修改佣金比例')
    return
  }
  
  const rate = parseFloat(commissionRate.value)
  if (isNaN(rate) || rate < 0 || rate > 1) {
    alert('佣金比例必须在 0-1 之间')
    return
  }
  
  commissionRateLoading.value = true
  try {
    await api.put('/system/configs/commission.rate', {
      config_value: String(commissionRate.value)
    })
    alert('佣金比例保存成功')
  } catch (err: any) {
    alert(err.response?.data?.detail || '保存失败')
  } finally {
    commissionRateLoading.value = false
  }
}

const fetchCommissionStats = async () => {
  try {
    const response = await api.get('/invite/commission/stats')
    if (response.data.success) {
      commissionStats.value = response.data.data
    }
  } catch (err) {
    console.error('Failed to fetch commission stats:', err)
  }
}

const fetchCommissionList = async () => {
  try {
    const params = {
      page: commissionPage.value,
      page_size: commissionPageSize.value
    }
    const response = await api.get('/invite/commission/list', { params })
    commissionList.value = response.data.data
    commissionTotal.value = response.data.total
  } catch (err) {
    console.error('Failed to fetch commission list:', err)
  }
}

const prevCommissionPage = () => {
  if (commissionPage.value > 1) {
    commissionPage.value--
    fetchCommissionList()
  }
}

const nextCommissionPage = () => {
  commissionPage.value++
  fetchCommissionList()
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
    image: prize.image,
    description: prize.description,
    probability: prize.probability,
    quantity: prize.quantity,
    sort_order: prize.sort_order,
    is_active: prize.is_active,
    prize_type: prize.prize_type,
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
    image: null,
    description: null,
    probability: 0.1,
    quantity: -1,
    sort_order: 0,
    is_active: true,
    prize_type: 'normal',
    value: 0
  }
}

const compressImage = (file: File, maxWidth: number = 200, maxHeight: number = 200, quality: number = 0.8): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        let width = img.width
        let height = img.height
        
        if (width > maxWidth || height > maxHeight) {
          const ratio = Math.min(maxWidth / width, maxHeight / height)
          width = Math.round(width * ratio)
          height = Math.round(height * ratio)
        }
        
        canvas.width = width
        canvas.height = height
        
        const ctx = canvas.getContext('2d')
        if (ctx) {
          ctx.drawImage(img, 0, 0, width, height)
          const compressedDataUrl = canvas.toDataURL('image/jpeg', quality)
          resolve(compressedDataUrl)
        } else {
          reject(new Error('无法创建 canvas context'))
        }
      }
      img.onerror = reject
      img.src = e.target?.result as string
    }
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

const handlePrizeImageUpload = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (file) {
    try {
      const compressedImage = await compressImage(file, 200, 200, 0.8)
      prizeForm.value.image = compressedImage
    } catch (err) {
      console.error('图片压缩失败:', err)
      const reader = new FileReader()
      reader.onload = (e) => {
        prizeForm.value.image = e.target?.result as string
      }
      reader.readAsDataURL(file)
    }
  }
}

const clearPrizeImage = () => {
  prizeForm.value.image = null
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
  if (isCriticalConfig(config.config_key) && !userStore.isSuperAdmin) {
    alert('该配置为系统关键配置，只有超级管理员可以修改')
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

const searchUsersForAdmin = () => {
  if (adminSearchDebounceTimer) {
    clearTimeout(adminSearchDebounceTimer)
  }
  
  adminSearchDebounceTimer = setTimeout(async () => {
    if (!newAdminSearch.value || newAdminSearch.value.length < 1) {
      newAdminOptions.value = []
      return
    }
    
    try {
      const params: any = {
        page: 1,
        page_size: 10,
        search: newAdminSearch.value
      }
      
      const response = await api.get<PaginatedResponse<User>>('/users/', { params })
      newAdminOptions.value = response.data.data
    } catch (err) {
      console.error('Failed to search users:', err)
    }
  }, 300)
}

const selectNewAdmin = (user: User) => {
  selectedNewAdmin.value = user
  newAdminSearch.value = ''
  newAdminOptions.value = []
}

const clearSelectedAdmin = () => {
  selectedNewAdmin.value = null
  newAdminSearch.value = ''
  newAdminOptions.value = []
}

const setAdmin = async () => {
  if (!selectedNewAdmin.value) return
  
  if (selectedNewAdmin.value.is_admin) {
    alert('该用户已是管理员')
    return
  }
  
  try {
    await api.put(`/users/${selectedNewAdmin.value.id}`, {
      is_admin: true
    })
    
    alert(`已成功将用户 ${selectedNewAdmin.value.username} 设为管理员`)
    clearSelectedAdmin()
    fetchUsers()
  } catch (err: any) {
    alert(err.response?.data?.detail || '设置失败')
  }
}

const revokeAdmin = async (user: User) => {
  if (user.is_super_admin) {
    alert('超级管理员不能被取消')
    return
  }
  
  if (!confirm(`确定要取消用户 ${user.username} 的管理员权限吗？`)) {
    return
  }
  
  try {
    await api.put(`/users/${user.id}`, {
      is_admin: false
    })
    
    alert(`已成功取消用户 ${user.username} 的管理员权限`)
    fetchUsers()
  } catch (err: any) {
    alert(err.response?.data?.detail || '取消失败')
  }
}

const fetchRechargeOverview = async () => {
  try {
    const params: any = {}
    if (rechargeStartDate.value) params.start_date = rechargeStartDate.value
    if (rechargeEndDate.value) params.end_date = rechargeEndDate.value
    
    const response = await api.get<RechargeOverview>('/system/orders/overview', { params })
    rechargeOverview.value = response.data
  } catch (err) {
    console.error('Failed to fetch recharge overview:', err)
  }
}

const fetchUserRechargeStats = async () => {
  try {
    const params: any = {
      page: rechargePage.value,
      page_size: rechargePageSize
    }
    if (rechargeSearch.value) params.search = rechargeSearch.value
    if (rechargeStartDate.value) params.start_date = rechargeStartDate.value
    if (rechargeEndDate.value) params.end_date = rechargeEndDate.value
    
    const response = await api.get<PaginatedResponse<UserRechargeStats>>('/system/orders/user-stats', { params })
    rechargeUserStats.value = response.data.data
    rechargeTotal.value = response.data.total
  } catch (err) {
    console.error('Failed to fetch user recharge stats:', err)
  }
}

const fetchRechargeOrders = async () => {
  try {
    const params: any = {
      page: rechargeOrderPage.value,
      page_size: rechargeOrderPageSize
    }
    if (rechargeOrderStatus.value) params.status = rechargeOrderStatus.value
    if (rechargeStartDate.value) params.start_date = rechargeStartDate.value
    if (rechargeEndDate.value) params.end_date = rechargeEndDate.value
    if (filteredUserId.value) params.user_id = filteredUserId.value
    
    const response = await api.get<PaginatedResponse<Order>>('/system/orders', { params })
    rechargeOrders.value = response.data.data
    rechargeOrderTotal.value = response.data.total
  } catch (err) {
    console.error('Failed to fetch recharge orders:', err)
  }
}

const viewUserRechargeRecords = (stat: UserRechargeStats) => {
  filteredUserId.value = stat.user_id
  filteredUserName.value = stat.username
  rechargeOrderPage.value = 1
  selectedRechargeTab.value = 'orders'
  fetchRechargeOrders()
}

const clearFilteredUser = () => {
  filteredUserId.value = null
  filteredUserName.value = ''
  rechargeOrderPage.value = 1
  fetchRechargeOrders()
}

const fetchRechargeTrend = async () => {
  try {
    const response = await api.get<TrendStats>('/system/stats/trend', {
      params: { days: rechargeTrendDays.value }
    })
    rechargeTrend.value = response.data
  } catch (err) {
    console.error('Failed to fetch recharge trend:', err)
  }
}

const fetchRechargeData = () => {
  if (selectedRechargeTab.value === 'overview') {
    fetchRechargeOverview()
  } else if (selectedRechargeTab.value === 'users') {
    rechargePage.value = 1
    fetchUserRechargeStats()
  } else if (selectedRechargeTab.value === 'orders') {
    rechargeOrderPage.value = 1
    fetchRechargeOrders()
  } else if (selectedRechargeTab.value === 'trend') {
    fetchRechargeTrend()
  }
}

const searchRechargeUsers = () => {
  rechargePage.value = 1
  fetchUserRechargeStats()
}

const prevRechargePage = () => {
  if (rechargePage.value > 1) {
    rechargePage.value--
    fetchUserRechargeStats()
  }
}

const nextRechargePage = () => {
  rechargePage.value++
  fetchUserRechargeStats()
}

const prevRechargeOrderPage = () => {
  if (rechargeOrderPage.value > 1) {
    rechargeOrderPage.value--
    fetchRechargeOrders()
  }
}

const nextRechargeOrderPage = () => {
  rechargeOrderPage.value++
  fetchRechargeOrders()
}

const getOrderStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'pending': '待支付',
    'paid': '已支付',
    'cancelled': '已取消',
    'refunded': '已退款'
  }
  return statusMap[status] || status
}

const getOrderStatusClass = (status: string) => {
  const classMap: Record<string, string> = {
    'pending': 'pending',
    'paid': 'active',
    'cancelled': 'inactive',
    'refunded': 'inactive'
  }
  return classMap[status] || ''
}

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  const month = (date.getMonth() + 1).toString().padStart(2, '0')
  const day = date.getDate().toString().padStart(2, '0')
  return `${month}-${day}`
}

const getTrendHeight = (value: number, type: 'orders' | 'amount') => {
  if (rechargeTrend.value.daily.length === 0) return 0
  
  let maxValue = 0
  for (const item of rechargeTrend.value.daily) {
    const val = type === 'orders' ? item.total_orders : item.total_amount
    if (val > maxValue) maxValue = val
  }
  
  if (maxValue === 0) return 0
  return Math.max((value / maxValue) * 100, 5)
}

const totalTrendOrders = computed(() => {
  return rechargeTrend.value.daily.reduce((sum, item) => sum + item.total_orders, 0)
})

const totalTrendAmount = computed(() => {
  return rechargeTrend.value.daily.reduce((sum, item) => sum + item.total_amount, 0)
})

const avgTrendOrders = computed(() => {
  if (rechargeTrend.value.daily.length === 0) return 0
  return totalTrendOrders.value / rechargeTrend.value.daily.length
})

const avgTrendAmount = computed(() => {
  if (rechargeTrend.value.daily.length === 0) return 0
  return totalTrendAmount.value / rechargeTrend.value.daily.length
})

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
  if (newTab === 'ranking') {
    rankingActiveTab.value = 'overall'
    fetchRankingLotteryTypes()
    fetchOverallRanking()
  }
  if (newTab === 'lottery-types') fetchLotteryTypes()
  if (newTab === 'configs') fetchConfigs()
  if (newTab === 'recharge') {
    fetchRechargeData()
  }
  if (newTab === 'admin-users') {
    fetchUsers()
  }
  if (newTab === 'grant-jackpot') {
    if (prizes.value.length === 0) fetchPrizes()
    if (lotteryTypes.value.length === 0) fetchLotteryTypes()
  }
  if (newTab === 'promotion') {
    fetchInviteStats()
    fetchInvitees()
  }
  if (newTab === 'all-admin-promotion') {
    fetchAllAdminPromotionStats()
  }
  if (newTab === 'commission') {
    fetchCommissionRate()
    fetchCommissionStats()
    fetchCommissionList()
  }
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

.prize-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
}

.prize-image {
  width: 40px;
  height: 40px;
  object-fit: cover;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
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

.image-upload-wrapper {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.image-preview {
  position: relative;
  display: inline-block;
  width: 120px;
  height: 120px;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
  border: 2px solid rgba(255, 215, 0, 0.3);
}

.remove-image-btn {
  position: absolute;
  top: -8px;
  right: -8px;
  width: 24px;
  height: 24px;
  background: #ff6b6b;
  color: white;
  border: none;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  transition: all 0.3s ease;
}

.remove-image-btn:hover {
  background: #ff4757;
  transform: scale(1.1);
}

.image-upload-label {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 120px;
  height: 120px;
  background: rgba(255, 255, 255, 0.03);
  border: 2px dashed rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.image-upload-label:hover {
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 215, 0, 0.05);
}

.image-input {
  display: none;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.upload-icon {
  font-size: 2rem;
  opacity: 0.6;
}

.upload-text {
  color: rgba(255, 255, 255, 0.5);
  font-size: 0.8rem;
  text-align: center;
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

.tab-subtitle {
  color: #a0a0a0;
  font-size: 0.95rem;
  margin-top: -10px;
  margin-bottom: 25px;
}

.grant-form {
  max-width: 500px;
  margin: 0 auto;
}

.user-select-wrapper {
  position: relative;
}

.user-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: #1a1a2e;
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 10px;
  margin-top: 5px;
  max-height: 200px;
  overflow-y: auto;
  z-index: 100;
}

.user-option {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 15px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.user-option:hover {
  background: rgba(255, 215, 0, 0.1);
}

.user-option .user-name {
  color: #fff;
  font-weight: 500;
  min-width: 100px;
}

.user-option .user-phone {
  color: #a0a0a0;
  font-size: 0.85rem;
  min-width: 120px;
}

.user-option .user-diamonds {
  color: #ffd700;
  font-size: 0.9rem;
  margin-left: auto;
}

.selected-user {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  margin-top: 10px;
}

.selected-user .user-avatar {
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  font-weight: bold;
  color: #1a1a2e;
}

.selected-user .user-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.selected-user .user-info .user-name {
  color: #fff;
  font-weight: 600;
  font-size: 1.1rem;
}

.selected-user .user-info .user-phone {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.selected-user .clear-btn {
  margin-left: auto;
  background: rgba(255, 107, 107, 0.2);
  color: #ff6b6b;
  border: none;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.2s ease;
}

.selected-user .clear-btn:hover {
  background: rgba(255, 107, 107, 0.3);
}

.form-select {
  width: 100%;
  padding: 12px 20px;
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
  color: #fff;
}

.grant-preview {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(255, 139, 0, 0.1) 100%);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 20px;
}

.preview-title {
  color: #ffd700;
  font-size: 1.1rem;
  margin: 0 0 15px 0;
}

.preview-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.preview-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.preview-label {
  color: #a0a0a0;
  min-width: 80px;
}

.preview-value {
  color: #fff;
  font-weight: 500;
}

.grant-btn {
  width: 100%;
  padding: 15px 30px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-weight: bold;
  font-size: 1.1rem;
  transition: all 0.3s ease;
}

.grant-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
}

.grant-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.records-table .user-info-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.records-table .user-id {
  color: #a0a0a0;
  font-size: 0.8rem;
}

.records-table .user-name {
  color: #fff;
  font-weight: 500;
}

.records-table .lottery-type-badge {
  display: inline-block;
  padding: 4px 10px;
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
  border-radius: 10px;
  font-size: 0.85rem;
}

.records-table .prize-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.records-table .prize-cell .prize-emoji {
  font-size: 1.3rem;
}

.records-table .prize-cell .prize-name {
  color: #fff;
}

.records-table .positive {
  color: #22c55e;
  font-weight: 500;
}

.recharge-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 25px;
  flex-wrap: wrap;
}

.recharge-tab-item {
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #a0a0a0;
  cursor: pointer;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.recharge-tab-item:hover {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
  color: #ffd700;
}

.recharge-tab-item.active {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 139, 0, 0.2) 100%);
  border-color: #ffd700;
  color: #ffd700;
  font-weight: 600;
}

.date-separator {
  color: #a0a0a0;
  display: flex;
  align-items: center;
  padding: 0 5px;
}

.amount-positive {
  color: #22c55e;
  font-weight: 600;
}

.order-no {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 0.85rem;
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
}

.status-badge.pending {
  background: rgba(255, 152, 0, 0.2);
  color: #ff9800;
}

.trend-chart-container {
  background: rgba(255, 255, 255, 0.02);
  border-radius: 15px;
  border: 1px solid rgba(255, 255, 255, 0.05);
  padding: 25px;
}

.trend-header {
  margin-bottom: 20px;
}

.trend-title {
  color: #ffd700;
  font-size: 1.2rem;
  margin: 0;
}

.trend-chart {
  display: flex;
  gap: 15px;
  align-items: flex-end;
  min-height: 250px;
  padding-bottom: 10px;
  overflow-x: auto;
}

.trend-item {
  flex: 1;
  min-width: 60px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.trend-date {
  color: #a0a0a0;
  font-size: 0.8rem;
  text-align: center;
}

.trend-bars {
  display: flex;
  gap: 5px;
  align-items: flex-end;
  height: 200px;
}

.trend-bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.trend-bar-label {
  color: #a0a0a0;
  font-size: 0.75rem;
  text-align: center;
  margin-bottom: 5px;
  white-space: nowrap;
}

.trend-bar {
  width: 25px;
  height: 180px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px 4px 0 0;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
}

.trend-bar-fill {
  width: 100%;
  border-radius: 4px 4px 0 0;
  transition: height 0.5s ease;
}

.trend-bar-fill.orders {
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
}

.trend-bar-fill.amount {
  background: linear-gradient(180deg, #ffd700 0%, #ff8c00 100%);
}

.trend-summary {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.summary-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.summary-label {
  color: #a0a0a0;
  font-size: 0.85rem;
}

.summary-value {
  color: #ffd700;
  font-size: 1.2rem;
  font-weight: 600;
}

.filter-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
  padding: 12px 16px;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 10px;
}

.filter-label {
  color: #a0a0a0;
  font-size: 0.9rem;
}

.filter-value {
  color: #ffd700;
  font-weight: 600;
}

.clear-filter-btn {
  margin-left: auto;
  padding: 6px 12px;
  background: rgba(255, 59, 48, 0.1);
  border: 1px solid rgba(255, 59, 48, 0.3);
  color: #ff3b30;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.clear-filter-btn:hover {
  background: rgba(255, 59, 48, 0.2);
}

.clickable-row {
  cursor: pointer;
  transition: background 0.3s ease;
}

.clickable-row:hover {
  background: rgba(255, 215, 0, 0.05);
}

.user-link {
  color: #667eea;
  cursor: pointer;
  text-decoration: underline;
  transition: color 0.3s ease;
}

.user-link:hover {
  color: #ffd700;
}

.action-btn {
  padding: 5px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.8rem;
  border: none;
  transition: all 0.3s ease;
}

.action-btn.view {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
}

.action-btn.view:hover {
  background: rgba(102, 126, 234, 0.2);
}

.action-btn.revoke {
  background: rgba(255, 59, 48, 0.1);
  color: #ff3b30;
}

.action-btn.revoke:hover {
  background: rgba(255, 59, 48, 0.2);
}

.text-muted {
  color: #666;
  font-size: 0.85rem;
}

.admin-info-card {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 25px;
}

.info-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.info-row:last-child {
  margin-bottom: 0;
}

.info-label {
  color: #a0a0a0;
  font-size: 0.9rem;
  min-width: 80px;
}

.info-value {
  color: #fff;
  font-weight: 500;
}

.info-value.super-admin {
  color: #ffd700;
  font-weight: 600;
}

.section-title {
  color: #ffd700;
  font-size: 1.1rem;
  margin: 0 0 15px 0;
}

.form-hint {
  color: #666;
  font-size: 0.85rem;
  margin: -10px 0 15px 0;
}

.admin-form {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
}

.grant-admin-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  border: none;
  border-radius: 10px;
  color: #1a1a2e;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 10px;
}

.grant-admin-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.grant-admin-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.role-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 500;
}

.role-badge.super {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.role-badge.normal {
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
  border: 1px solid rgba(102, 126, 234, 0.3);
}

.user-admin {
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 10px;
}

.user-admin.yes {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
}

.user-admin.no {
  background: rgba(100, 100, 100, 0.2);
  color: #888;
}

@media (max-width: 768px) {
  .recharge-tabs {
    flex-direction: column;
  }
  
  .recharge-tab-item {
    text-align: center;
  }
  
  .trend-summary {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .trend-chart {
    min-height: 200px;
  }
  
  .trend-bar {
    width: 20px;
    height: 150px;
  }
}

.invite-card {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.05) 0%, rgba(255, 139, 0, 0.05) 100%);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 20px;
}

.invite-header {
  margin-bottom: 15px;
}

.invite-header h3 {
  color: #ffd700;
  font-size: 1.1rem;
  margin: 0;
}

.invite-code-section {
  display: flex;
  justify-content: center;
}

.invite-code-display {
  display: flex;
  align-items: center;
  gap: 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 215, 0, 0.3);
  border-radius: 12px;
  padding: 15px 30px;
}

.invite-code {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 2rem;
  font-weight: bold;
  color: #ffd700;
  letter-spacing: 5px;
}

.invite-link-section {
  display: flex;
  justify-content: center;
}

.invite-link-display {
  display: flex;
  gap: 10px;
  width: 100%;
  max-width: 600px;
}

.link-input {
  flex: 1;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #e0e0e0;
  font-size: 0.9rem;
}

.link-input:disabled {
  opacity: 0.7;
}

.link-actions {
  display: flex;
  gap: 8px;
}

.copy-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  border: none;
  border-radius: 10px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.copy-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.3);
}

.copy-btn.small {
  padding: 8px 16px;
  font-size: 0.85rem;
}

.qrcode-btn {
  padding: 12px 20px;
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
  border: 1px solid rgba(102, 126, 234, 0.3);
  border-radius: 10px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.qrcode-btn:hover {
  background: rgba(102, 126, 234, 0.3);
}

.invite-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
}

.invite-stats .stat-item {
  flex: 1;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
}

.invite-stats .stat-value {
  display: block;
  font-size: 2rem;
  font-weight: bold;
  color: #ffd700;
  margin-bottom: 5px;
}

.invite-stats .stat-label {
  display: block;
  color: #a0a0a0;
  font-size: 0.9rem;
}

.invite-list-section {
  margin-top: 20px;
}

.qrcode-modal {
  text-align: center;
  max-width: 350px !important;
}

.qrcode-hint {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin-top: -10px;
  margin-bottom: 20px;
}

.qrcode-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  margin-bottom: 15px;
}

.qrcode-image {
  width: 200px;
  height: 200px;
  border-radius: 8px;
}

.qrcode-loading {
  color: #a0a0a0;
  padding: 40px;
}

.qrcode-info {
  margin-bottom: 20px;
}

.qrcode-info p {
  color: #e0e0e0;
  margin: 0;
}

.qrcode-info .highlight {
  color: #ffd700;
  font-weight: bold;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 1.2rem;
}

@media (max-width: 768px) {
  .invite-stats {
    flex-direction: column;
  }
  
  .invite-link-display {
    flex-direction: column;
  }
  
  .link-actions {
    justify-content: stretch;
  }
  
  .link-actions button {
    flex: 1;
  }
}

.commission-rate-section {
  display: flex;
  justify-content: center;
}

.commission-rate-form {
  width: 100%;
  max-width: 500px;
}

.rate-input-group {
  margin-bottom: 20px;
}

.rate-input-group .form-label {
  display: block;
  margin-bottom: 8px;
  color: #e0e0e0;
  font-size: 0.95rem;
}

.rate-input-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
}

.rate-input {
  flex: 1;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #e0e0e0;
  font-size: 1rem;
}

.rate-percent {
  padding: 12px 20px;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 10px;
  color: #ffd700;
  font-size: 1.1rem;
  font-weight: 600;
  min-width: 80px;
  text-align: center;
}

.rate-hint {
  padding: 15px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: 10px;
  margin-bottom: 20px;
}

.rate-hint p {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin: 0;
  line-height: 1.6;
}

.commission-amount {
  color: #22c55e !important;
  font-weight: 600;
}

.description-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 0.85rem;
  color: #888;
}

@media (max-width: 768px) {
  .rate-input-wrapper {
    flex-direction: column;
  }
  
  .rate-input-wrapper .rate-input {
    width: 100%;
  }
  
  .rate-input-wrapper .rate-percent {
    width: 100%;
  }
}

.action-btn.refund {
  background: rgba(255, 59, 48, 0.1);
  color: #ff3b30;
}

.action-btn.refund:hover:not(:disabled) {
  background: rgba(255, 59, 48, 0.2);
}

.order-detail-modal {
  max-width: 500px;
}

.order-detail-content {
  max-height: 400px;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.detail-section:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.detail-title {
  color: #ffd700;
  font-size: 0.95rem;
  margin: 0 0 12px 0;
}

.detail-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
}

.detail-label {
  color: #a0a0a0;
  font-size: 0.85rem;
}

.detail-value {
  color: #fff;
  font-size: 0.85rem;
  font-weight: 500;
}

.form-textarea {
  width: 100%;
  padding: 12px 15px;
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #fff;
  font-size: 0.9rem;
  resize: vertical;
  min-height: 80px;
}

.form-textarea:focus {
  outline: none;
  border-color: #ffd700;
  background: rgba(255, 215, 0, 0.05);
}

.form-textarea::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.refund-modal {
  max-width: 450px;
}

.refund-warning {
  background: rgba(255, 59, 48, 0.1);
  border: 1px solid rgba(255, 59, 48, 0.3);
  border-radius: 10px;
  padding: 15px;
  margin-bottom: 20px;
}

.warning-text {
  color: #ff6b6b;
  font-size: 0.9rem;
  margin: 0;
  text-align: center;
}

.refund-info {
  background: rgba(255, 255, 255, 0.02);
  border-radius: 8px;
  padding: 12px;
  margin-top: 12px;
}

.refund-highlight {
  color: #ff6b6b !important;
  font-weight: 600;
}

.submit-btn.danger {
  background: linear-gradient(135deg, #ff3b30 0%, #dc2626 100%);
  color: #fff;
}

.submit-btn.danger:hover:not(:disabled) {
  box-shadow: 0 4px 15px rgba(255, 59, 48, 0.3);
}

.submit-btn.danger:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.stock-warning-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  background: linear-gradient(135deg, rgba(255, 59, 48, 0.15) 0%, rgba(255, 140, 0, 0.15) 100%);
  border: 2px solid rgba(255, 59, 48, 0.4);
  border-radius: 10px;
  padding: 15px 20px;
  margin-bottom: 20px;
  animation: warningPulse 2s ease-in-out infinite;
}

@keyframes warningPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 59, 48, 0.3);
  }
  50% {
    box-shadow: 0 0 15px 5px rgba(255, 59, 48, 0.2);
  }
}

.warning-icon {
  font-size: 1.5rem;
  animation: warningShake 0.5s ease-in-out infinite;
}

@keyframes warningShake {
  0%, 100% {
    transform: rotate(-5deg);
  }
  50% {
    transform: rotate(5deg);
  }
}

.warning-text {
  color: #fff;
  font-size: 0.95rem;
}

.warning-prizes {
  color: #ff6b6b;
  font-weight: 600;
  margin-left: 5px;
}

.stock-value {
  font-weight: 500;
  color: #e0e0e0;
}

.stock-value.warning {
  color: #ff6b6b;
  font-weight: 600;
}

.stock-warning-row {
  background: rgba(255, 59, 48, 0.08) !important;
}

.stock-warning-row td {
  border-top: 1px solid rgba(255, 59, 48, 0.2) !important;
  border-bottom: 1px solid rgba(255, 59, 48, 0.2) !important;
}

.stock-warning-row .stock-value {
  animation: stockWarningBlink 1s ease-in-out infinite;
}

@keyframes stockWarningBlink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.ranking-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.ranking-tab-btn {
  padding: 8px 20px;
  border: none;
  background: rgba(255, 255, 255, 0.05);
  color: #a0a0a0;
  font-size: 0.95rem;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.ranking-tab-btn:hover {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
}

.ranking-tab-btn.active {
  background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
  color: #1a1a2e;
  font-weight: 600;
  border-color: #ffd700;
}

.ranking-content {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.ranking-section {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255, 215, 0, 0.1);
}

.ranking-section .section-title {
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

.ranking-item .rank-number {
  width: 40px;
  height: 40px;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 1.1rem;
  font-weight: bold;
  color: #a0a0a0;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 50%;
}

.ranking-item .rank-number.gold {
  background: radial-gradient(circle at 30% 30%, #fff7cc 0%, #ffd700 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
}

.ranking-item .rank-number.silver {
  background: radial-gradient(circle at 30% 30%, #f5f5f5 0%, #c0c0c0 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(192, 192, 192, 0.5);
}

.ranking-item .rank-number.bronze {
  background: radial-gradient(circle at 30% 30%, #deb887 0%, #cd7f32 100%);
  color: #1a1a2e;
  box-shadow: 0 0 15px rgba(205, 127, 50, 0.5);
}

.ranking-item .user-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ranking-item .user-id {
  font-size: 0.8rem;
  color: #666;
}

.ranking-item .username {
  font-size: 0.95rem;
  color: #fff;
  font-weight: 500;
}

.ranking-item .rank-value {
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

.exchanged-row {
  background: rgba(34, 197, 94, 0.08) !important;
}

.exchanged-row td {
  border-top: 1px solid rgba(34, 197, 94, 0.2) !important;
  border-bottom: 1px solid rgba(34, 197, 94, 0.2) !important;
}

.status-badge.exchanged {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.status-badge.not-exchanged {
  background: rgba(156, 163, 175, 0.2);
  color: #9ca3af;
}

.shipment-status {
  font-size: 0.8rem;
  padding: 4px 10px;
}

.shipment-status.shipment-pending {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.shipment-status.shipment-shipped {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.shipment-status.shipment-received {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.shipment-status.no-order {
  background: rgba(156, 163, 175, 0.1);
  color: #9ca3af;
}

.action-btn.detail {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
}

.action-btn.detail:hover:not(:disabled) {
  background: rgba(59, 130, 246, 0.2);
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
  min-width: 180px;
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
  min-width: 100px;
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
  gap: 16px;
}

.shipment-detail-content .detail-section {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 10px;
  padding: 15px;
  margin-bottom: 0;
  border-bottom: none;
}

.section-header {
  color: #ffd700;
  font-size: 0.95rem;
  font-weight: 600;
  margin: 0 0 12px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px 20px;
}

.shipment-detail-content .detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 0;
  justify-content: flex-start;
}

.detail-item.full-width {
  grid-column: 1 / -1;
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
  gap: 14px;
}

.status-display {
  display: flex;
  align-items: center;
}

.form-select {
  width: 100%;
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
  background: rgba(255, 215, 0, 0.05);
}

.form-select option {
  background: #1a1a2e;
  color: #fff;
}

.form-hint {
  color: #a0a0a0;
  font-size: 0.8rem;
  margin-top: 5px;
}
</style>
