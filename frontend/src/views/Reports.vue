<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>学业报告</span>
      </template>

      <!-- 报告列表 -->
      <el-table :data="reports" stripe style="width: 100%">
        <el-table-column prop="title" label="报告标题" min-width="200" />
        <el-table-column prop="format" label="格式" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small">{{ row.format }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="生成时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewReport(row.id)">查看</el-button>
            <el-button type="danger" size="small" @click="deleteReport(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="reports.length === 0" class="empty-tip">
        <el-icon size="48" color="#ccc"><Notebook /></el-icon>
        <p>暂无报告，请先到"学业规划"页面生成报告</p>
        <el-button type="primary" @click="$router.push('/plans')" style="margin-top: 12px">
          去生成报告
        </el-button>
      </div>
    </el-card>

    <!-- 报告预览弹窗 -->
    <el-dialog v-model="reportVisible" title="学业报告预览" width="800px" top="5vh">
      <div v-if="reportContent" class="report-preview" v-html="reportContent"></div>
      <div class="report-actions">
        <el-button type="success" @click="downloadReport">下载HTML</el-button>
        <el-button @click="reportVisible = false">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getReports, getReportDetail } from '../api/services'

const router = useRouter()
const route = useRoute()

const reports = ref([])
const reportVisible = ref(false)
const reportContent = ref('')
const currentReportId = ref(null)

const fetchReports = async () => {
  try {
    reports.value = await getReports()

    // 如果从Plans页跳转过来带了report_id，自动打开
    const reportId = route.query.report_id
    if (reportId) {
      viewReport(reportId)
    }
  } catch (error) {
    // 忽略
  }
}

const viewReport = async (reportId) => {
  try {
    const res = await getReportDetail(reportId)
    reportContent.value = res.content
    currentReportId.value = reportId
    reportVisible.value = true
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const downloadReport = () => {
  const blob = new Blob([reportContent.value], { type: 'text/html' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `学途智导学业报告_${new Date().toISOString().slice(0, 10)}.html`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('下载成功')
}

const formatTime = (time) => {
  if (!time) return ''
  const d = new Date(time)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

onMounted(fetchReports)
</script>

<style scoped>
.page-container {
  padding: 20px;
}

.empty-tip {
  text-align: center;
  padding: 40px;
  color: #999;
}

.empty-tip p {
  margin-top: 12px;
}

.report-preview {
  max-height: 60vh;
  overflow-y: auto;
  padding: 20px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.report-actions {
  margin-top: 16px;
  text-align: center;
}
</style>
