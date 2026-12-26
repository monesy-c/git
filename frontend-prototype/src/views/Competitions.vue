<template>
  <div class="container">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="logo">
        <span class="logo-icon">学</span>
        <span class="logo-text">学途智导</span>
      </div>
      <el-menu mode="horizontal" :default-active="'/competitions'" router class="nav-menu">
        <el-menu-item index="/profile">个人信息</el-menu-item>
        <el-menu-item index="/report">学业报告</el-menu-item>
        <el-menu-item index="/competitions">竞赛推荐</el-menu-item>
      </el-menu>
      <AIDialog />
    </div>

    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">竞赛推荐</h1>
      <p class="page-subtitle">根据你的专业和兴趣，推荐适合参加的竞赛</p>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filterCategory" placeholder="按类别筛选" clearable style="width: 180px">
        <el-option label="算法与编程" value="算法与编程" />
        <el-option label="数学应用" value="数学应用" />
        <el-option label="创新创业" value="创新创业" />
        <el-option label="电子设计" value="电子设计" />
        <el-option label="学术科技" value="学术科技" />
      </el-select>

      <el-select v-model="filterLevel" placeholder="按级别筛选" clearable style="width: 150px">
        <el-option label="国家级" value="国家级" />
      </el-select>

      <el-input
        v-model="searchText"
        placeholder="搜索竞赛名称"
        clearable
        style="width: 250px"
        :prefix-icon="Search"
      />
    </div>

    <!-- 竞赛卡片网格 -->
    <div class="comp-grid">
      <div
        v-for="comp in filteredCompetitions"
        :key="comp.id"
        class="comp-card"
        @click="showDetail(comp)"
      >
        <!-- 卡片头部 -->
        <div class="comp-card-header">
          <div class="comp-name">{{ comp.name }}</div>
          <div class="comp-tags">
            <el-tag size="small" type="warning">{{ comp.level }}</el-tag>
            <el-tag size="small" type="info">{{ comp.category }}</el-tag>
          </div>
        </div>

        <!-- 匹配度 -->
        <div class="match-section">
          <div class="match-label">匹配度</div>
          <el-progress
            :percentage="comp.matchScore"
            :color="getMatchColor(comp.matchScore)"
            :stroke-width="8"
            :text-inside="true"
          />
        </div>

        <!-- 基本信息 -->
        <div class="comp-info">
          <div class="info-item">
            <span class="info-label">主办单位</span>
            <span class="info-value">{{ comp.organizer }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">组队要求</span>
            <span class="info-value">{{ comp.teamSize }}</span>
          </div>
        </div>

        <!-- 评分 -->
        <div class="comp-scores">
          <div class="score-item">
            <span class="score-label">难度</span>
            <el-rate :model-value="comp.difficulty" disabled size="small" />
          </div>
          <div class="score-item">
            <span class="score-label">含金量</span>
            <el-rate :model-value="comp.valueScore" disabled size="small" />
          </div>
        </div>

        <!-- 时间 -->
        <div class="comp-time">
          <span class="time-item">
            <el-icon><Calendar /></el-icon>
            {{ comp.registerTime }}
          </span>
          <span class="time-item">
            <el-icon><Timer /></el-icon>
            {{ comp.competitionTime }}
          </span>
        </div>

        <!-- 描述 -->
        <p class="comp-desc">{{ comp.description }}</p>
      </div>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="竞赛详情"
      width="600px"
    >
      <div v-if="currentComp" class="detail-content">
        <h2 class="detail-name">{{ currentComp.name }}</h2>
        <div class="detail-tags">
          <el-tag type="warning">{{ currentComp.level }}</el-tag>
          <el-tag type="info">{{ currentComp.category }}</el-tag>
          <el-tag type="success">匹配度 {{ currentComp.matchScore }}%</el-tag>
        </div>

        <el-descriptions :column="2" border class="detail-desc">
          <el-descriptions-item label="主办单位">{{ currentComp.organizer }}</el-descriptions-item>
          <el-descriptions-item label="组队要求">{{ currentComp.teamSize }}</el-descriptions-item>
          <el-descriptions-item label="报名时间">{{ currentComp.registerTime }}</el-descriptions-item>
          <el-descriptions-item label="比赛时间">{{ currentComp.competitionTime }}</el-descriptions-item>
          <el-descriptions-item label="难度">
            <el-rate :model-value="currentComp.difficulty" disabled size="small" />
          </el-descriptions-item>
          <el-descriptions-item label="含金量">
            <el-rate :model-value="currentComp.valueScore" disabled size="small" />
          </el-descriptions-item>
        </el-descriptions>

        <div class="detail-section">
          <h3>竞赛介绍</h3>
          <p>{{ currentComp.description }}</p>
        </div>

        <div class="detail-section">
          <h3>备赛建议</h3>
          <p>{{ currentComp.preparation }}</p>
        </div>

        <div class="detail-section">
          <h3>获奖情况</h3>
          <el-alert :title="currentComp.awards" type="success" show-icon :closable="false" />
        </div>

        <div class="detail-actions">
          <el-button type="primary" size="large" @click="handleApply">
            <el-icon><CircleCheck /></el-icon>
            我要参加
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import AIDialog from '../components/AIDialog.vue'
import { competitionsData } from '../mock/data'

const filterCategory = ref('')
const filterLevel = ref('')
const searchText = ref('')
const detailVisible = ref(false)
const currentComp = ref(null)

const filteredCompetitions = computed(() => {
  return competitionsData.filter(comp => {
    if (filterCategory.value && comp.category !== filterCategory.value) {
      return false
    }
    if (filterLevel.value && comp.level !== filterLevel.value) {
      return false
    }
    if (searchText.value && !comp.name.includes(searchText.value)) {
      return false
    }
    return true
  })
})

const showDetail = (comp) => {
  currentComp.value = comp
  detailVisible.value = true
}

const handleApply = () => {
  ElMessage.success('已标记为"我要参加"，开始备赛吧！')
  detailVisible.value = false
}

const getMatchColor = (score) => {
  if (score >= 88) return '#52c41a'
  if (score >= 80) return '#1a73e8'
  return '#faad14'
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

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--primary-dark);
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.comp-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.comp-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: var(--shadow);
  transition: all 0.3s;
  cursor: pointer;
}

.comp-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.comp-card-header {
  margin-bottom: 16px;
}

.comp-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary-dark);
  margin-bottom: 8px;
  line-height: 1.4;
}

.comp-tags {
  display: flex;
  gap: 8px;
}

.match-section {
  margin-bottom: 16px;
}

.match-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.comp-info {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-label {
  font-size: 12px;
  color: var(--text-placeholder);
}

.info-value {
  font-size: 13px;
  color: var(--text);
  font-weight: 500;
}

.comp-scores {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
}

.score-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.score-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.comp-time {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  font-size: 12px;
  color: var(--text-secondary);
}

.time-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.comp-desc {
  font-size: 13px;
  color: var(--text);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.detail-content {
  padding: 10px 0;
}

.detail-name {
  font-size: 22px;
  font-weight: 700;
  color: var(--primary-dark);
  margin-bottom: 12px;
}

.detail-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.detail-desc {
  margin-bottom: 20px;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary);
  margin-bottom: 8px;
}

.detail-section p {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text);
}

.detail-actions {
  text-align: center;
  margin-top: 24px;
}

.detail-actions .el-button {
  padding: 12px 40px;
  font-size: 16px;
}
</style>
