<template>
  <div class="dashboard">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="16" class="stat-row">
      <el-col :span="6">
        <div class="stat-card gpa">
          <div class="stat-icon"><el-icon><DataLine /></el-icon></div>
          <div class="stat-body">
            <div class="stat-value">{{ overview.profile?.gpa ?? '—' }}</div>
            <div class="stat-label">当前 GPA</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card credit">
          <div class="stat-icon"><el-icon><CreditCard /></el-icon></div>
          <div class="stat-body">
            <div class="stat-value">{{ overview.progress?.total_credits ?? 0 }}<span class="unit">/{{ overview.progress?.required_credits ?? 160 }}</span></div>
            <div class="stat-label">已修学分 / 毕业要求</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card remain">
          <div class="stat-icon"><el-icon><Timer /></el-icon></div>
          <div class="stat-body">
            <div class="stat-value">{{ overview.progress?.remaining_credits ?? 0 }}</div>
            <div class="stat-label">剩余学分</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card gap">
          <div class="stat-icon"><el-icon><Aim /></el-icon></div>
          <div class="stat-body">
            <div class="stat-value">{{ gapText }}</div>
            <div class="stat-label">目标差距（GPA）</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="14">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-header">
              <span class="panel-title">绩点趋势</span>
              <span v-if="overview.gap_analysis" class="panel-extra">
                目标 {{ overview.gap_analysis.target_gpa }}
              </span>
            </div>
          </template>
          <div ref="trendRef" class="chart trend-chart"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-header">
              <span class="panel-title">成绩分布</span>
            </div>
          </template>
          <div ref="pieRef" class="chart pie-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="chart-row">
      <el-col :span="10">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-header">
              <span class="panel-title">学分达成度</span>
            </div>
          </template>
          <div ref="gaugeRef" class="chart gauge-chart"></div>
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-header">
              <span class="panel-title">学业风险提醒</span>
            </div>
          </template>
          <div class="warnings">
            <div
              v-for="(w, i) in overview.warnings"
              :key="i"
              class="warning-item"
              :class="`warn-${w.level}`"
            >
              <el-icon><WarningFilled /></el-icon>
              <div class="warning-body">
                <div class="warning-type">{{ w.type }}</div>
                <div class="warning-msg">{{ w.message }}</div>
              </div>
            </div>
            <div v-if="!overview.warnings?.length" class="empty-tip">
              暂无风险提醒
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 推荐竞赛 -->
    <el-card shadow="never" class="panel comp-panel">
      <template #header>
        <div class="panel-header">
          <span class="panel-title">值得关注的竞赛</span>
          <el-button link type="primary" @click="$router.push('/competitions')">
            查看全部 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </template>
      <div class="comp-grid">
        <div
          v-for="c in overview.top_competitions"
          :key="c.id"
          class="comp-item"
          @click="$router.push('/competitions')"
        >
          <el-tag size="small" :type="levelType(c.level)">{{ c.level }}</el-tag>
          <span class="comp-name">{{ c.name }}</span>
          <span class="comp-register">{{ c.register_time }}</span>
        </div>
        <div v-if="!overview.top_competitions?.length" class="empty-tip">
          暂无竞赛数据
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { getDashboardOverview } from '../api/services'

const overview = ref({})
const trendRef = ref(null)
const pieRef = ref(null)
const gaugeRef = ref(null)

const charts = []

const gapText = computed(() => {
  const g = overview.value.gap_analysis
  if (!g) return '未设置'
  return g.gap >= 0 ? `+${g.gap}` : `${g.gap}`
})

const levelType = (level) => {
  const map = { '国家级': 'danger', '省级': 'warning', '校级': 'success', '市级': 'primary' }
  return map[level] || 'info'
}

function initChart(el, option) {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption(option)
  charts.push(chart)
  return chart
}

function renderTrend() {
  const trend = overview.value.gpa_trend || []
  if (!trend.length) {
    initChart(trendRef.value, emptyOption('录入成绩后展示绩点趋势'))
    return
  }
  const target = overview.value.gap_analysis?.target_gpa
  const option = {
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: trend.map(t => t.semester),
      axisLine: { lineStyle: { color: '#cbd5e1' } },
      axisLabel: { color: '#64748b' }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 4,
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#eef1f6' } },
      axisLabel: { color: '#64748b' }
    },
    series: [{
      type: 'line',
      data: trend.map(t => t.gpa),
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { width: 3, color: '#4a90e2' },
      itemStyle: { color: '#4a90e2' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(74,144,226,0.25)' },
          { offset: 1, color: 'rgba(74,144,226,0.02)' }
        ])
      },
      markLine: target ? {
        silent: true,
        symbol: 'none',
        lineStyle: { type: 'dashed', color: '#7b5cf0' },
        label: { formatter: `目标 ${target}`, color: '#7b5cf0' },
        data: [{ yAxis: target }]
      } : undefined
    }]
  }
  initChart(trendRef.value, option)
}

function renderPie() {
  const dist = overview.value.grade_distribution || []
  if (!dist.length) {
    initChart(pieRef.value, emptyOption('暂无成绩分布'))
    return
  }
  const colors = { A: '#10b981', B: '#4a90e2', C: '#f59e0b', D: '#ef4444', F: '#7f1d1d' }
  const option = {
    tooltip: { trigger: 'item', formatter: '{b}：{c} 门（{d}%）' },
    legend: { bottom: 0, textStyle: { color: '#64748b' } },
    color: dist.map(d => colors[d.name] || '#94a3b8'),
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: true,
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { formatter: '{b}\n{c}门' },
      data: dist
    }]
  }
  initChart(pieRef.value, option)
}

function renderGauge() {
  const pct = overview.value.progress?.progress_pct ?? 0
  const option = {
    series: [{
      type: 'gauge',
      startAngle: 210,
      endAngle: -30,
      min: 0,
      max: 100,
      progress: {
        show: true,
        width: 18,
        itemStyle: { color: '#4a90e2' }
      },
      axisLine: { lineStyle: { width: 18, color: [[1, '#eef1f6']] } },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      pointer: { show: false },
      anchor: { show: false },
      detail: {
        valueAnimation: true,
        formatter: '{value}%',
        fontSize: 28,
        fontWeight: 'bold',
        color: '#1f2937',
        offsetCenter: [0, 0]
      },
      title: { show: true, offsetCenter: [0, '35%'], color: '#94a3b8', fontSize: 13 },
      data: [{ value: pct, name: '毕业学分达成度' }]
    }]
  }
  initChart(gaugeRef.value, option)
}

function emptyOption(text) {
  return {
    title: { text, left: 'center', top: 'center', textStyle: { color: '#cbd5e1', fontSize: 14, fontWeight: 'normal' } }
  }
}

function resizeCharts() {
  charts.forEach(c => c.resize())
}

async function fetchData() {
  try {
    overview.value = await getDashboardOverview()
  } catch (error) {
    // 拦截器已处理
  }
  // 等 DOM 渲染后初始化图表
  await nextTickRender()
}

function nextTickRender() {
  return new Promise(resolve => {
    requestAnimationFrame(() => {
      renderTrend()
      renderPie()
      renderGauge()
      resolve()
    })
  })
}

function handleResize() {
  resizeCharts()
}

onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
})
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
}

.stat-row {
  margin-bottom: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  min-height: 92px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}

.stat-card.gpa .stat-icon { background: #e3f2fd; color: #1976d2; }
.stat-card.credit .stat-icon { background: #e8f5e9; color: #388e3c; }
.stat-card.remain .stat-icon { background: #fff3e0; color: #f57c00; }
.stat-card.gap .stat-icon { background: #f3e8ff; color: #7b5cf0; }

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.1;
}

.stat-value .unit {
  font-size: 14px;
  color: #94a3b8;
  font-weight: 400;
}

.stat-label {
  font-size: 13px;
  color: #94a3b8;
  margin-top: 4px;
}

.chart-row {
  margin-bottom: 16px;
}

.panel {
  border-radius: 12px;
  border: none;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-title {
  font-size: 15px;
  font-weight: 600;
  color: #1f2937;
}

.panel-extra {
  font-size: 13px;
  color: #7b5cf0;
}

.chart {
  width: 100%;
}

.trend-chart { height: 280px; }
.pie-chart { height: 280px; }
.gauge-chart { height: 260px; }

.warnings {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 220px;
  max-height: 260px;
  overflow-y: auto;
}

.warning-item {
  display: flex;
  gap: 10px;
  padding: 12px 14px;
  border-radius: 8px;
  align-items: flex-start;
}

.warning-item .el-icon {
  margin-top: 2px;
  flex-shrink: 0;
}

.warn-高 { background: #fef2f2; color: #b91c1c; }
.warn-中 { background: #fff7ed; color: #c2410c; }
.warn-低, .warn-正常 { background: #f0fdf4; color: #15803d; }

.warning-type {
  font-weight: 600;
  font-size: 14px;
}

.warning-msg {
  font-size: 13px;
  opacity: 0.9;
  margin-top: 2px;
  line-height: 1.5;
}

.empty-tip {
  text-align: center;
  color: #cbd5e1;
  padding: 30px 0;
  font-size: 14px;
}

.comp-panel {
  margin-top: 16px;
}

.comp-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.comp-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border: 1px solid #eef1f6;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.comp-item:hover {
  border-color: #4a90e2;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.12);
  transform: translateY(-2px);
}

.comp-name {
  flex: 1;
  font-size: 14px;
  color: #1f2937;
  font-weight: 500;
}

.comp-register {
  font-size: 12px;
  color: #94a3b8;
  white-space: nowrap;
}
</style>
