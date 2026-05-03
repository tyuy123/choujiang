<template>
  <div class="dashboard-container">
    <div class="dashboard-header">
      <h2 class="dashboard-title">📊 数据概览</h2>
      <div class="dashboard-controls">
        <select v-model="trendDays" class="days-select" @change="fetchDashboardData">
          <option :value="7">最近7天</option>
          <option :value="14">最近14天</option>
          <option :value="30">最近30天</option>
        </select>
        <button class="refresh-btn" @click="fetchDashboardData" :disabled="isLoading">
          {{ isLoading ? '加载中...' : '🔄 刷新' }}
        </button>
      </div>
    </div>

    <div class="overview-cards">
      <div class="overview-card users">
        <div class="card-icon">👥</div>
        <div class="card-info">
          <span class="card-value">{{ dashboardData?.user_stats?.total_users || 0 }}</span>
          <span class="card-label">总用户数</span>
        </div>
        <div class="card-trend">
          <span class="trend-label">活跃用户</span>
          <span class="trend-value">{{ dashboardData?.user_stats?.active_users || 0 }}</span>
        </div>
      </div>

      <div class="overview-card spins">
        <div class="card-icon">🎰</div>
        <div class="card-info">
          <span class="card-value">{{ formatNumber(dashboardData?.lottery_stats?.total_spins) }}</span>
          <span class="card-label">总抽奖次数</span>
        </div>
        <div class="card-trend">
          <span class="trend-label">消耗钻石</span>
          <span class="trend-value">{{ formatNumber(dashboardData?.lottery_stats?.total_diamonds_spent) }}</span>
        </div>
      </div>

      <div class="overview-card revenue">
        <div class="card-icon">💰</div>
        <div class="card-info">
          <span class="card-value">¥{{ formatNumber(dashboardData?.order_stats?.total_amount) }}</span>
          <span class="card-label">总充值金额</span>
        </div>
        <div class="card-trend">
          <span class="trend-label">已支付订单</span>
          <span class="trend-value">{{ dashboardData?.order_stats?.paid_orders || 0 }}</span>
        </div>
      </div>

      <div class="overview-card diamonds">
        <div class="card-icon">💎</div>
        <div class="card-info">
          <span class="card-value">{{ formatNumber(dashboardData?.user_stats?.total_diamonds) }}</span>
          <span class="card-label">用户总钻石</span>
        </div>
        <div class="card-trend">
          <span class="trend-label">发放钻石</span>
          <span class="trend-value">{{ formatNumber(dashboardData?.lottery_stats?.total_diamonds_earned) }}</span>
        </div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-card full-width">
        <div class="chart-header">
          <h3 class="chart-title">📈 业务趋势</h3>
          <div class="chart-legend">
            <span class="legend-item"><span class="legend-dot blue"></span>新增用户</span>
            <span class="legend-item"><span class="legend-dot green"></span>抽奖次数</span>
            <span class="legend-item"><span class="legend-dot yellow"></span>充值金额</span>
          </div>
        </div>
        <div ref="trendChartRef" class="chart-container"></div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">🧑‍🤝‍🧑 性别分布</h3>
        <div ref="genderChartRef" class="chart-container pie-chart"></div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">📊 年龄分布</h3>
        <div ref="ageChartRef" class="chart-container"></div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">🎁 奖品中奖分布</h3>
        <div ref="prizeChartRef" class="chart-container donut-chart"></div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">🎰 抽奖类型分布</h3>
        <div ref="lotteryTypeChartRef" class="chart-container"></div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">📍 地区分布 (Top 10)</h3>
        <div ref="regionChartRef" class="chart-container"></div>
      </div>
    </div>

    <div class="realtime-trend">
      <div class="chart-card full-width">
        <div class="chart-header">
          <h3 class="chart-title">📉 股票式趋势图</h3>
          <div class="chart-legend">
            <span class="legend-item"><span class="legend-dot purple"></span>钻石消耗</span>
            <span class="legend-item"><span class="legend-dot orange"></span>钻石获得</span>
          </div>
        </div>
        <div ref="stockChartRef" class="chart-container stock-chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import api from '../api'

const trendDays = ref(7)
const isLoading = ref(false)
const dashboardData = ref<any>(null)

const trendChartRef = ref<HTMLElement>()
const genderChartRef = ref<HTMLElement>()
const ageChartRef = ref<HTMLElement>()
const prizeChartRef = ref<HTMLElement>()
const lotteryTypeChartRef = ref<HTMLElement>()
const regionChartRef = ref<HTMLElement>()
const stockChartRef = ref<HTMLElement>()

let trendChart: echarts.ECharts | null = null
let genderChart: echarts.ECharts | null = null
let ageChart: echarts.ECharts | null = null
let prizeChart: echarts.ECharts | null = null
let lotteryTypeChart: echarts.ECharts | null = null
let regionChart: echarts.ECharts | null = null
let stockChart: echarts.ECharts | null = null

const formatNumber = (num: number | undefined) => {
  if (num === undefined || num === null) return '0'
  if (num >= 100000000) {
    return (num / 100000000).toFixed(2) + '亿'
  } else if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toLocaleString()
}

const fetchDashboardData = async () => {
  isLoading.value = true
  try {
    const response = await api.get('/system/stats/dashboard', {
      params: {
        days: trendDays.value,
        region_limit: 10
      }
    })
    dashboardData.value = response.data
    await nextTick()
    initAllCharts()
  } catch (err) {
    console.error('Failed to fetch dashboard data:', err)
  } finally {
    isLoading.value = false
  }
}

const initAllCharts = () => {
  initTrendChart()
  initGenderChart()
  initAgeChart()
  initPrizeChart()
  initLotteryTypeChart()
  initRegionChart()
  initStockChart()
}

const initTrendChart = () => {
  if (!trendChartRef.value) return
  if (trendChart) trendChart.dispose()
  
  trendChart = echarts.init(trendChartRef.value, 'dark')
  
  const dailyData = dashboardData.value?.trend_stats?.daily || []
  const dates = dailyData.map((d: any) => d.date.toString().slice(5))
  const newUsers = dailyData.map((d: any) => d.new_users)
  const totalSpins = dailyData.map((d: any) => d.total_spins)
  const totalAmount = dailyData.map((d: any) => d.total_amount)

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['新增用户', '抽奖次数', '充值金额'],
      textStyle: { color: '#a0a0a0' },
      top: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' }
    },
    yAxis: [
      {
        type: 'value',
        name: '用户/抽奖',
        position: 'left',
        axisLine: { lineStyle: { color: '#333' } },
        axisLabel: { color: '#a0a0a0' },
        splitLine: { lineStyle: { color: '#222' } }
      },
      {
        type: 'value',
        name: '充值金额(元)',
        position: 'right',
        axisLine: { lineStyle: { color: '#333' } },
        axisLabel: { color: '#a0a0a0' },
        splitLine: { show: false }
      }
    ],
    series: [
      {
        name: '新增用户',
        type: 'line',
        smooth: true,
        itemStyle: { color: '#667eea' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
            { offset: 1, color: 'rgba(102, 126, 234, 0.05)' }
          ])
        },
        data: newUsers
      },
      {
        name: '抽奖次数',
        type: 'line',
        smooth: true,
        itemStyle: { color: '#22c55e' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(34, 197, 94, 0.3)' },
            { offset: 1, color: 'rgba(34, 197, 94, 0.05)' }
          ])
        },
        data: totalSpins
      },
      {
        name: '充值金额',
        type: 'line',
        smooth: true,
        yAxisIndex: 1,
        itemStyle: { color: '#ffd700' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(255, 215, 0, 0.3)' },
            { offset: 1, color: 'rgba(255, 215, 0, 0.05)' }
          ])
        },
        data: totalAmount
      }
    ]
  }

  trendChart.setOption(option)
}

const initGenderChart = () => {
  if (!genderChartRef.value) return
  if (genderChart) genderChart.dispose()
  
  genderChart = echarts.init(genderChartRef.value, 'dark')
  
  const genderStats = dashboardData.value?.gender_stats
  const data = [
    { value: genderStats?.male || 0, name: '男', itemStyle: { color: '#667eea' } },
    { value: genderStats?.female || 0, name: '女', itemStyle: { color: '#f06595' } },
    { value: genderStats?.other || 0, name: '保密', itemStyle: { color: '#764ba2' } },
    { value: genderStats?.unknown || 0, name: '未设置', itemStyle: { color: '#666' } }
  ].filter(item => item.value > 0)

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: { color: '#a0a0a0' }
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['60%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#1a1a2e',
          borderWidth: 2
        },
        label: {
          show: true,
          color: '#a0a0a0'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        data: data
      }
    ]
  }

  genderChart.setOption(option)
}

const initAgeChart = () => {
  if (!ageChartRef.value) return
  if (ageChart) ageChart.dispose()
  
  ageChart = echarts.init(ageChartRef.value, 'dark')
  
  const ageGroups = dashboardData.value?.age_stats?.age_groups || []
  const labels = ageGroups.map((g: any) => g.group)
  const values = ageGroups.map((g: any) => g.count)

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: labels,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' },
      splitLine: { lineStyle: { color: '#222' } }
    },
    series: [
      {
        type: 'bar',
        data: values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  }

  ageChart.setOption(option)
}

const initPrizeChart = () => {
  if (!prizeChartRef.value) return
  if (prizeChart) prizeChart.dispose()
  
  prizeChart = echarts.init(prizeChartRef.value, 'dark')
  
  const prizeDistribution = dashboardData.value?.lottery_stats?.prize_distribution || []
  const colors = ['#ffd700', '#667eea', '#22c55e', '#f06595', '#ff8c00', '#764ba2', '#06b6d4', '#f59e0b']
  
  const data = prizeDistribution.slice(0, 8).map((p: any, i: number) => ({
    value: p.count,
    name: p.prize_name,
    itemStyle: { color: colors[i % colors.length] }
  }))

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}次 ({d}%)'
    },
    legend: {
      type: 'scroll',
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: '#a0a0a0', fontSize: 10 }
    },
    series: [
      {
        type: 'pie',
        radius: ['30%', '60%'],
        center: ['35%', '50%'],
        data: data,
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 12,
            fontWeight: 'bold'
          }
        }
      }
    ]
  }

  prizeChart.setOption(option)
}

const initLotteryTypeChart = () => {
  if (!lotteryTypeChartRef.value) return
  if (lotteryTypeChart) lotteryTypeChart.dispose()
  
  lotteryTypeChart = echarts.init(lotteryTypeChartRef.value, 'dark')
  
  const typeStats = dashboardData.value?.lottery_type_stats || []
  const labels = typeStats.map((t: any) => t.lottery_type_name)
  const values = typeStats.map((t: any) => t.count)

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' },
      splitLine: { lineStyle: { color: '#222' } }
    },
    yAxis: {
      type: 'category',
      data: labels,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' }
    },
    series: [
      {
        type: 'bar',
        data: values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#ffd700' },
            { offset: 1, color: '#ff8c00' }
          ]),
          borderRadius: [0, 4, 4, 0]
        }
      }
    ]
  }

  lotteryTypeChart.setOption(option)
}

const initRegionChart = () => {
  if (!regionChartRef.value) return
  if (regionChart) regionChart.dispose()
  
  regionChart = echarts.init(regionChartRef.value, 'dark')
  
  const provinces = dashboardData.value?.region_stats?.provinces || []
  const labels = provinces.map((p: any) => p.province)
  const values = provinces.map((p: any) => p.count)

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: labels,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { 
        color: '#a0a0a0',
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' },
      splitLine: { lineStyle: { color: '#222' } }
    },
    series: [
      {
        type: 'bar',
        data: values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#22c55e' },
            { offset: 1, color: '#16a34a' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  }

  regionChart.setOption(option)
}

const initStockChart = () => {
  if (!stockChartRef.value) return
  if (stockChart) stockChart.dispose()
  
  stockChart = echarts.init(stockChartRef.value, 'dark')
  
  const dailyData = dashboardData.value?.trend_stats?.daily || []
  const dates = dailyData.map((d: any) => d.date.toString().slice(5))
  const diamondsSpent = dailyData.map((d: any) => d.total_diamonds_spent)
  const diamondsEarned = dailyData.map((d: any) => d.total_diamonds_earned)

  const maxValue = Math.max(...diamondsSpent, ...diamondsEarned, 1)
  const maSpent = calculateMA(diamondsSpent, 3)
  const maEarned = calculateMA(diamondsEarned, 3)

  const option: echarts.EChartsOption = {
    title: {
      text: '钻石流动趋势 (MA3 移动平均)',
      textStyle: { color: '#a0a0a0', fontSize: 12 },
      left: 'center',
      top: 10
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['消耗钻石', '获得钻石', '消耗MA3', '获得MA3'],
      textStyle: { color: '#a0a0a0' },
      top: 35
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: 80,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: { lineStyle: { color: '#333' } },
      axisLabel: { color: '#a0a0a0' },
      splitLine: { lineStyle: { color: '#222' } }
    },
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      }
    ],
    series: [
      {
        name: '消耗钻石',
        type: 'line',
        data: diamondsSpent,
        itemStyle: { color: '#ef4444' },
        lineStyle: { width: 2 },
        symbol: 'circle',
        symbolSize: 6
      },
      {
        name: '获得钻石',
        type: 'line',
        data: diamondsEarned,
        itemStyle: { color: '#22c55e' },
        lineStyle: { width: 2 },
        symbol: 'circle',
        symbolSize: 6
      },
      {
        name: '消耗MA3',
        type: 'line',
        data: maSpent,
        itemStyle: { color: '#f97316' },
        lineStyle: { type: 'dashed', width: 1.5 },
        symbol: 'none'
      },
      {
        name: '获得MA3',
        type: 'line',
        data: maEarned,
        itemStyle: { color: '#84cc16' },
        lineStyle: { type: 'dashed', width: 1.5 },
        symbol: 'none'
      }
    ]
  }

  stockChart.setOption(option)
}

const calculateMA = (data: number[], dayCount: number) => {
  const result: (number | string)[] = []
  for (let i = 0; i < data.length; i++) {
    if (i < dayCount - 1) {
      result.push('-')
      continue
    }
    let sum = 0
    for (let j = 0; j < dayCount; j++) {
      sum += data[i - j]
    }
    result.push(+(sum / dayCount).toFixed(0))
  }
  return result
}

const handleResize = () => {
  trendChart?.resize()
  genderChart?.resize()
  ageChart?.resize()
  prizeChart?.resize()
  lotteryTypeChart?.resize()
  regionChart?.resize()
  stockChart?.resize()
}

watch(trendDays, () => {
  fetchDashboardData()
})

onMounted(() => {
  fetchDashboardData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  genderChart?.dispose()
  ageChart?.dispose()
  prizeChart?.dispose()
  lotteryTypeChart?.dispose()
  regionChart?.dispose()
  stockChart?.dispose()
})
</script>

<style scoped>
.dashboard-container {
  width: 100%;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.dashboard-title {
  color: #ffd700;
  font-size: 1.5rem;
  margin: 0;
}

.dashboard-controls {
  display: flex;
  gap: 10px;
  align-items: center;
}

.days-select {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  color: #e0e0e0;
  cursor: pointer;
}

.days-select:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
}

.refresh-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  cursor: pointer;
  transition: all 0.3s ease;
}

.refresh-btn:hover:not(:disabled) {
  transform: scale(1.05);
}

.refresh-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.overview-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.overview-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.overview-card.users {
  border-left: 4px solid #667eea;
}

.overview-card.spins {
  border-left: 4px solid #22c55e;
}

.overview-card.revenue {
  border-left: 4px solid #ffd700;
}

.overview-card.diamonds {
  border-left: 4px solid #f06595;
}

.card-icon {
  font-size: 2.5rem;
}

.card-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.card-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #fff;
}

.card-label {
  font-size: 0.85rem;
  color: #a0a0a0;
}

.card-trend {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 3px;
  padding-left: 15px;
  border-left: 1px solid rgba(255, 255, 255, 0.1);
}

.trend-label {
  font-size: 0.75rem;
  color: #666;
}

.trend-value {
  font-size: 1rem;
  font-weight: 600;
  color: #ffd700;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.chart-card {
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.95) 0%, rgba(22, 33, 62, 0.95) 100%);
  border-radius: 16px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.chart-title {
  color: #fff;
  font-size: 1rem;
  margin: 0;
}

.chart-legend {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.85rem;
  color: #a0a0a0;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.legend-dot.blue { background: #667eea; }
.legend-dot.green { background: #22c55e; }
.legend-dot.yellow { background: #ffd700; }
.legend-dot.purple { background: #764ba2; }
.legend-dot.orange { background: #ff8c00; }

.chart-container {
  width: 100%;
  height: 280px;
}

.chart-container.pie-chart,
.chart-container.donut-chart {
  height: 250px;
}

.chart-container.stock-chart {
  height: 350px;
}

.realtime-trend {
  margin-top: 20px;
}

@media (max-width: 1200px) {
  .overview-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .overview-cards {
    grid-template-columns: 1fr;
  }
  
  .overview-card {
    flex-direction: column;
    text-align: center;
  }
  
  .card-trend {
    border-left: none;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    padding-left: 0;
    padding-top: 10px;
    align-items: center;
  }
  
  .chart-legend {
    flex-wrap: wrap;
    gap: 10px;
  }
}
</style>
