<template>
  <div class="container">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="logo">
        <span class="logo-icon">学</span>
        <span class="logo-text">学途智导</span>
      </div>
      <el-menu mode="horizontal" :default-active="'/report'" router class="nav-menu">
        <el-menu-item index="/profile">个人信息</el-menu-item>
        <el-menu-item index="/report">学业报告</el-menu-item>
        <el-menu-item index="/competitions">竞赛推荐</el-menu-item>
      </el-menu>
      <AIDialog />
    </div>

    <!-- 报告标题 -->
    <div class="report-header">
      <h1 class="report-title">学业规划报告</h1>
      <p class="report-subtitle">{{ reportData.user.name }} · {{ reportData.user.major }} · {{ reportData.user.grade }}</p>
    </div>

    <!-- GPA概览卡片 -->
    <div class="gpa-overview">
      <div class="gpa-card current">
        <div class="gpa-label">当前GPA</div>
        <div class="gpa-value">{{ reportData.currentGpa.toFixed(2) }}</div>
        <div class="gpa-bar">
          <div class="gpa-bar-fill" :style="{ width: (reportData.currentGpa / 4 * 100) + '%' }"></div>
        </div>
      </div>
      <div class="gpa-arrow">→</div>
      <div class="gpa-card target">
        <div class="gpa-label">目标GPA</div>
        <div class="gpa-value">{{ reportData.targetGpa.toFixed(2) }}</div>
        <div class="gpa-bar">
          <div class="gpa-bar-fill" :style="{ width: (reportData.targetGpa / 4 * 100) + '%' }"></div>
        </div>
      </div>
      <div class="gap-box">
        <div class="gap-label">差距</div>
        <div class="gap-value" :class="{ 'gap-warning': reportData.gap > 0.3 }">
          {{ reportData.gap.toFixed(2) }}
        </div>
        <div class="gap-tip">{{ reportData.gap > 0.3 ? '需努力提升' : '接近目标' }}</div>
      </div>
    </div>

    <!-- 学期规划 -->
    <div class="card">
      <h2 class="section-title">
        <el-icon><Calendar /></el-icon>
        分学期规划
      </h2>

      <el-timeline>
        <el-timeline-item
          v-for="(sem, idx) in reportData.semesters"
          :key="idx"
          :timestamp="sem.grade"
          placement="top"
          :type="idx === 0 ? 'primary' : idx === reportData.semesters.length - 1 ? 'success' : ''"
        >
          <div class="sem-card">
            <div class="sem-header">
              <span class="sem-focus">{{ sem.focus }}</span>
              <el-tag type="info" size="small">GPA目标: {{ sem.gpaTarget.toFixed(2) }}</el-tag>
            </div>

            <div class="sem-content">
              <div class="content-section">
                <div class="section-label">
                  <el-icon><Reading /></el-icon>
                  重点课程
                </div>
                <div class="course-list">
                  <div v-for="course in sem.courses" :key="course.name" class="course-item">
                    <span class="course-name">{{ course.name }}</span>
                    <span class="course-credit">{{ course.credit }}学分</span>
                    <span class="course-score">目标{{ course.targetScore }}分</span>
                    <el-tag size="small" :type="course.importance === '高' ? 'danger' : 'warning'">
                      {{ course.importance }}
                    </el-tag>
                  </div>
                </div>
              </div>

              <div class="content-section">
                <div class="section-label">
                  <el-icon><Trophy /></el-icon>
                  建议竞赛
                </div>
                <div class="comp-list">
                  <div v-for="comp in sem.competitions" :key="comp.name" class="comp-item">
                    <span class="comp-name">{{ comp.name }}</span>
                    <el-tag size="small" type="warning">{{ comp.level }}</el-tag>
                    <span class="comp-time">{{ comp.time }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </div>

    <!-- 风险提醒 -->
    <div class="card">
      <h2 class="section-title">
        <el-icon><Warning /></el-icon>
        风险提醒
      </h2>
      <div class="risk-list">
        <div v-for="(risk, idx) in reportData.risks" :key="idx" class="risk-item" :class="`risk-${risk.level}`">
          <div class="risk-icon">
            <el-icon v-if="risk.level === '高'"><CircleCloseFilled /></el-icon>
            <el-icon v-else-if="risk.level === '中'"><WarningFilled /></el-icon>
            <el-icon v-else><InfoFilled /></el-icon>
          </div>
          <div class="risk-content">
            <div class="risk-level">{{ risk.level }}风险</div>
            <div class="risk-text">{{ risk.text }}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 导出按钮 -->
    <div class="export-area">
      <el-button type="success" size="large" @click="exportReport">
        <el-icon><Download /></el-icon>
        导出报告
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import AIDialog from '../components/AIDialog.vue'
import { reportData } from '../mock/data'

const exportReport = () => {
  ElMessage.success('报告已生成，正在准备下载...')
}
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 0;
  margin-bottom: 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--primary), var(--primary-light));
  color: white;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  font-weight: 700;
}

.logo-text {
  font-size: 22px;
  font-weight: 700;
  color: var(--primary-dark);
}

.nav-menu {
  border-bottom: none !important;
  flex: 1;
  margin: 0 40px;
}

.report-header {
  text-align: center;
  margin-bottom: 24px;
}

.report-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--primary-dark);
  margin-bottom: 8px;
}

.report-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
}

.gpa-overview {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 30px;
  background: white;
  padding: 24px;
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  margin-bottom: 20px;
}

.gpa-card {
  text-align: center;
  min-width: 160px;
}

.gpa-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.gpa-value {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 12px;
}

.current .gpa-value {
  color: var(--primary);
}

.target .gpa-value {
  color: var(--success);
}

.gpa-bar {
  height: 8px;
  background: #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
}

.gpa-bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.8s ease;
}

.current .gpa-bar-fill {
  background: linear-gradient(90deg, var(--primary), var(--primary-light));
}

.target .gpa-bar-fill {
  background: linear-gradient(90deg, var(--success), #73d13d);
}

.gpa-arrow {
  font-size: 32px;
  color: var(--text-placeholder);
}

.gap-box {
  text-align: center;
  min-width: 100px;
}

.gap-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.gap-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--warning);
  margin-bottom: 4px;
}

.gap-warning {
  color: var(--danger) !important;
}

.gap-tip {
  font-size: 12px;
  color: var(--text-placeholder);
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: var(--primary-dark);
  margin-bottom: 20px;
}

.sem-card {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 8px;
}

.sem-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.sem-focus {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary);
}

.sem-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.section-label {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.course-list, .comp-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.course-item, .comp-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  background: white;
  border-radius: 6px;
  font-size: 13px;
}

.course-name, .comp-name {
  flex: 1;
  font-weight: 500;
}

.course-credit, .comp-time {
  color: var(--text-secondary);
  font-size: 12px;
}

.course-score {
  color: var(--primary);
  font-weight: 600;
}

.risk-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.risk-item {
  display: flex;
  gap: 12px;
  padding: 14px;
  border-radius: 8px;
}

.risk-高 {
  background: #fef0f0;
  border-left: 4px solid var(--danger);
}

.risk-中 {
  background: #fdf6ec;
  border-left: 4px solid var(--warning);
}

.risk-低 {
  background: #f0f5ff;
  border-left: 4px solid var(--primary);
}

.risk-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.risk-高 .risk-icon { color: var(--danger); }
.risk-中 .risk-icon { color: var(--warning); }
.risk-低 .risk-icon { color: var(--primary); }

.risk-content {
  flex: 1;
}

.risk-level {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 4px;
}

.risk-高 .risk-level { color: var(--danger); }
.risk-中 .risk-level { color: var(--warning); }
.risk-低 .risk-level { color: var(--primary); }

.risk-text {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text);
}

.export-area {
  text-align: center;
  padding: 24px 0;
}

.export-area .el-button {
  padding: 12px 32px;
  font-size: 16px;
}
</style>
