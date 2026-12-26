<template>
  <div class="comp-page">
    <el-card shadow="never" class="panel">
      <template #header>
        <div class="card-header">
          <span class="panel-title">竞赛导航</span>
          <el-button type="primary" size="small" @click="fetchRecommendations">
            <el-icon><Refresh /></el-icon> 重新推荐
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 智能推荐 -->
        <el-tab-pane label="智能推荐" name="recommend">
          <el-row :gutter="16">
            <el-col :span="8" v-for="comp in recommendations" :key="comp.id">
              <el-card class="comp-card" shadow="hover" @click="showDetail(comp)">
                <div class="comp-header">
                  <h3 class="comp-name">{{ comp.name }}</h3>
                  <el-tag size="small" :type="getLevelType(comp.level)">{{ comp.level }}</el-tag>
                </div>

                <div class="comp-meta">
                  <span>难度 <el-rate :model-value="comp.difficulty" disabled size="small" /></span>
                  <span>含金量 <el-rate :model-value="comp.value_score" disabled size="small" /></span>
                </div>

                <div class="comp-info">
                  <p><el-icon><User /></el-icon> {{ comp.team_size || '不限' }}</p>
                  <p><el-icon><Calendar /></el-icon> {{ comp.register_time || '见官网' }}</p>
                </div>

                <div class="comp-match">
                  <el-progress
                    :percentage="Math.round((comp.match_score || 0) * 100)"
                    :color="getMatchColor(comp.match_score)"
                  />
                  <span class="match-label">匹配度</span>
                </div>

                <p class="comp-desc">{{ comp.description }}</p>
              </el-card>
            </el-col>
          </el-row>
          <div v-if="!recommendations.length" class="empty-tip">
            <el-icon size="44" color="#ccc"><Trophy /></el-icon>
            <p>暂无推荐，点击「重新推荐」获取适合你的竞赛</p>
          </div>
        </el-tab-pane>

        <!-- 竞赛日历 -->
        <el-tab-pane label="竞赛日历" name="calendar">
          <div class="calendar-hint">按报名月份整理，提前规划，不错过关键节点</div>
          <el-timeline v-if="calendar.length" class="calendar-timeline">
            <el-timeline-item
              v-for="m in calendar"
              :key="m.month"
              :timestamp="m.label"
              placement="top"
              type="primary"
            >
              <div class="month-group">
                <div v-for="c in m.competitions" :key="c.id" class="cal-item" @click="showCalendarDetail(c)">
                  <div class="cal-item-head">
                    <span class="cal-name">{{ c.name }}</span>
                    <el-tag size="small" :type="getLevelType(c.level)">{{ c.level }}</el-tag>
                  </div>
                  <div class="cal-meta">
                    <span>报名：{{ c.register_time }}</span>
                    <span>比赛：{{ c.competition_time || '待定' }}</span>
                    <span v-if="c.team_size">组队：{{ c.team_size }}</span>
                  </div>
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
          <div v-else class="empty-tip">
            <p>暂无竞赛日历数据</p>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 竞赛详情弹窗 -->
    <el-dialog v-model="detailVisible" title="竞赛详情" width="620px">
      <div v-if="currentComp" class="comp-detail">
        <h2>{{ currentComp.name }}</h2>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="主办单位">{{ currentComp.organizer || '—' }}</el-descriptions-item>
          <el-descriptions-item label="级别">
            <el-tag :type="getLevelType(currentComp.level)">{{ currentComp.level }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="难度">
            <el-rate :model-value="currentComp.difficulty" disabled />
          </el-descriptions-item>
          <el-descriptions-item label="含金量">
            <el-rate :model-value="currentComp.value_score" disabled />
          </el-descriptions-item>
          <el-descriptions-item label="类别">{{ currentComp.category || '—' }}</el-descriptions-item>
          <el-descriptions-item label="组队">{{ currentComp.team_size || '—' }}</el-descriptions-item>
          <el-descriptions-item label="报名时间">{{ currentComp.register_time || '—' }}</el-descriptions-item>
          <el-descriptions-item label="比赛时间">{{ currentComp.competition_time || '—' }}</el-descriptions-item>
          <el-descriptions-item label="相关专业">{{ currentComp.related_majors || '—' }}</el-descriptions-item>
          <el-descriptions-item label="获奖率">{{ currentComp.award_rate != null ? currentComp.award_rate + '%' : '—' }}</el-descriptions-item>
        </el-descriptions>

        <h3 class="detail-sub">竞赛介绍</h3>
        <p>{{ currentComp.description || '暂无介绍' }}</p>

        <h3 class="detail-sub">备赛建议</h3>
        <p>{{ currentComp.preparation_tips || '暂无备赛建议' }}</p>

        <div class="detail-actions">
          <el-button type="primary" @click="$router.push('/team')">
            <el-icon><Connection /></el-icon> 去组队
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { recommendCompetitions, getCompetitionCalendar, getCompetitionDetail } from '../api/services'

const activeTab = ref('recommend')
const recommendations = ref([])
const calendar = ref([])
const detailVisible = ref(false)
const currentComp = ref(null)

const fetchRecommendations = async () => {
  try {
    const res = await recommendCompetitions({ limit: 6 })
    recommendations.value = res.recommendations || []
  } catch (error) {
    // 忽略
  }
}

const fetchCalendar = async () => {
  try {
    const res = await getCompetitionCalendar()
    calendar.value = res.by_month || []
  } catch (error) {
    // 忽略
  }
}

const showDetail = (comp) => {
  currentComp.value = comp
  detailVisible.value = true
}

const showCalendarDetail = async (c) => {
  try {
    const detail = await getCompetitionDetail(c.id)
    currentComp.value = detail
    detailVisible.value = true
  } catch (error) {
    // 拉取失败时降级展示摘要
    showDetail(c)
  }
}

const getLevelType = (level) => {
  const map = { '国家级': 'danger', '省级': 'warning', '校级': 'success', '市级': 'primary' }
  return map[level] || 'info'
}

const getMatchColor = (score) => {
  if (score >= 0.7) return '#52c41a'
  if (score >= 0.5) return '#faad14'
  return '#f5222d'
}

onMounted(() => {
  fetchRecommendations()
  fetchCalendar()
})
</script>

<style scoped>
.panel {
  border-radius: 12px;
  border: none;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.comp-card {
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 16px;
}

.comp-card:hover {
  transform: translateY(-2px);
}

.comp-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.comp-name {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  flex: 1;
  margin-right: 8px;
}

.comp-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 12px;
  font-size: 13px;
  color: #666;
}

.comp-info {
  margin-bottom: 12px;
  font-size: 13px;
  color: #666;
}

.comp-info p {
  margin: 4px 0;
  display: flex;
  align-items: center;
  gap: 6px;
}

.comp-match {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.match-label {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
}

.comp-desc {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.empty-tip {
  text-align: center;
  padding: 40px;
  color: #999;
}

.empty-tip p {
  margin-top: 12px;
}

.calendar-hint {
  font-size: 13px;
  color: #94a3b8;
  margin-bottom: 16px;
}

.calendar-timeline {
  padding-left: 4px;
}

.month-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.cal-item {
  border: 1px solid #eef1f6;
  border-radius: 8px;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 0.2s;
}

.cal-item:hover {
  border-color: #4a90e2;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.1);
}

.cal-item-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.cal-name {
  font-weight: 600;
  color: #1f2937;
  font-size: 14px;
}

.cal-meta {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #64748b;
}

.comp-detail h2 {
  color: #1a73e8;
  margin-bottom: 20px;
}

.detail-sub {
  color: #333;
  margin: 20px 0 8px;
}

.comp-detail p {
  color: #666;
  line-height: 1.8;
  margin-bottom: 16px;
}

.detail-actions {
  margin-top: 20px;
  text-align: center;
}
</style>
