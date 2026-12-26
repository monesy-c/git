<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>学业规划</span>
          <el-button type="primary" @click="handleGenerate" :loading="loading">
            生成我的学业规划
          </el-button>
        </div>
      </template>

      <!-- 规划列表 -->
      <el-timeline v-if="plans.length > 0">
        <el-timeline-item
          v-for="plan in plans"
          :key="plan.id"
          :timestamp="plan.created_at"
          placement="top"
          @click="loadPlanDetail(plan.id)"
        >
          <el-card>
            <div class="plan-summary">
              <h3>{{ plan.title }}</h3>
              <div class="plan-meta">
                <el-tag v-if="plan.target_gpa" size="small">目标GPA: {{ plan.target_gpa }}</el-tag>
                <el-tag size="small" type="info">{{ plan.semester }}</el-tag>
              </div>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>

      <div v-else class="empty-tip">
        <el-icon size="48" color="#ccc"><Document /></el-icon>
        <p>暂无规划，点击"生成我的学业规划"开始</p>
      </div>
    </el-card>

    <!-- 规划详情弹窗 -->
    <el-dialog v-model="detailVisible" title="学业规划详情" width="700px">
      <div v-if="planDetail" class="plan-detail">
        <h2>{{ planDetail.title }}</h2>

        <!-- 基本信息 -->
        <div class="detail-section">
          <h3>基本信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="姓名">{{ planDetail.content.user_info?.name }}</el-descriptions-item>
            <el-descriptions-item label="专业">{{ planDetail.content.user_info?.major }}</el-descriptions-item>
            <el-descriptions-item label="学校">{{ planDetail.content.user_info?.school }}</el-descriptions-item>
            <el-descriptions-item label="年级">{{ planDetail.content.user_info?.grade }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 学业现状 -->
        <div class="detail-section">
          <h3>学业现状</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="当前GPA">{{ planDetail.content.current_status?.gpa }}</el-descriptions-item>
            <el-descriptions-item label="已修学分">{{ planDetail.content.current_status?.total_credits }}</el-descriptions-item>
            <el-descriptions-item label="剩余学分">{{ planDetail.content.current_status?.remaining_credits }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 目标差距分析 -->
        <div v-if="planDetail.content.gap_analysis" class="detail-section">
          <h3>目标差距分析</h3>
          <el-alert
            :title="planDetail.content.gap_analysis.message"
            :type="planDetail.content.gap_analysis.is_achievable ? 'success' : 'warning'"
            show-icon
            :closable="false"
          />
          <el-descriptions :column="2" border style="margin-top: 12px;">
            <el-descriptions-item label="当前GPA">{{ planDetail.content.gap_analysis.current_gpa }}</el-descriptions-item>
            <el-descriptions-item label="目标GPA">{{ planDetail.content.gap_analysis.target_gpa }}</el-descriptions-item>
            <el-descriptions-item label="差距">{{ planDetail.content.gap_analysis.gap }}</el-descriptions-item>
            <el-descriptions-item label="剩余课程需达绩点">{{ planDetail.content.gap_analysis.required_avg_gpa }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 分学期规划 -->
        <div class="detail-section">
          <h3>分学期规划</h3>
          <div class="semester-list">
            <div v-for="(sem, i) in planDetail.content.semester_plans" :key="i" class="semester-item">
              <div class="semester-header">
                <strong>{{ sem.grade }} - {{ sem.semester }}</strong>
              </div>
              <p class="semester-focus">{{ sem.focus }}</p>
              <ul>
                <li v-for="(task, j) in sem.key_tasks" :key="j">{{ task }}</li>
              </ul>
            </div>
          </div>
        </div>

        <!-- 竞赛推荐 -->
        <div class="detail-section">
          <h3>竞赛推荐</h3>
          <div class="comp-list">
            <div v-for="comp in planDetail.content.competition_recommendations?.slice(0, 3)" :key="comp.id" class="comp-item">
              <strong>{{ comp.name }}</strong>
              <el-tag size="small" :type="getLevelType(comp.level)">{{ comp.level }}</el-tag>
              <span class="match-score">匹配度: {{ Math.round(comp.match_score * 100) }}%</span>
            </div>
          </div>
        </div>

        <!-- 风险提醒 -->
        <div class="detail-section">
          <h3>风险提醒</h3>
          <div class="risk-list">
            <div v-for="(risk, i) in planDetail.risk_warnings" :key="i"
                 class="risk-item" :class="`risk-${risk.level}`">
              <strong>[{{ risk.type }}]</strong> {{ risk.message }}
            </div>
          </div>
        </div>

        <div class="report-action">
          <el-button type="success" @click="handleGenerateReport(planDetail.id)">
            生成学业报告
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { generatePlan, getPlans, getPlanDetail, generateReport } from '../api/services'

const plans = ref([])
const detailVisible = ref(false)
const planDetail = ref(null)
const loading = ref(false)

const fetchPlans = async () => {
  try {
    plans.value = await getPlans()
  } catch (error) {
    // 忽略
  }
}

const handleGenerate = async () => {
  loading.value = true
  try {
    const res = await generatePlan()
    ElMessage.success('规划生成成功')
    await fetchPlans()
    // 自动打开详情
    loadPlanDetail(res.plan_id)
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}

const loadPlanDetail = async (planId) => {
  try {
    planDetail.value = await getPlanDetail(planId)
    detailVisible.value = true
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const handleGenerateReport = async (planId) => {
  try {
    const res = await generateReport(planId)
    ElMessage.success('报告生成成功')
    detailVisible.value = false
    // 跳转到报告页
    window.open(`/reports?report_id=${res.report_id}`, '_blank')
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const getLevelType = (level) => {
  const map = { '国家级': 'danger', '省级': 'warning', '校级': 'success' }
  return map[level] || 'info'
}

onMounted(fetchPlans)
</script>

<style scoped>
.page-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.plan-summary h3 {
  font-size: 16px;
  margin-bottom: 8px;
}

.plan-meta {
  display: flex;
  gap: 8px;
}

.empty-tip {
  text-align: center;
  padding: 40px;
  color: #999;
}

.empty-tip p {
  margin-top: 12px;
}

.plan-detail h2 {
  color: #1a73e8;
  margin-bottom: 20px;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h3 {
  font-size: 16px;
  color: #333;
  margin-bottom: 12px;
  padding-left: 10px;
  border-left: 4px solid #1a73e8;
}

.semester-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.semester-item {
  background: #f5f5f5;
  padding: 12px 16px;
  border-radius: 8px;
}

.semester-focus {
  color: #1a73e8;
  margin: 4px 0 8px;
  font-size: 14px;
}

.semester-item ul {
  padding-left: 20px;
  line-height: 1.8;
  font-size: 14px;
  color: #666;
}

.comp-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.comp-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #f5f5f5;
  border-radius: 6px;
}

.comp-item strong {
  flex: 1;
}

.match-score {
  font-size: 12px;
  color: #666;
}

.risk-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.risk-item {
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 14px;
}

.risk-高 {
  background: #ffebee;
  color: #c62828;
}

.risk-中 {
  background: #fff3e0;
  color: #ef6c00;
}

.risk-低 {
  background: #e8f5e9;
  color: #2e7d32;
}

.report-action {
  margin-top: 24px;
  text-align: center;
}
</style>
