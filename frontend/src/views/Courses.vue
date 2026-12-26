<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>绩点测算器</span>
          <div>
            <el-button type="success" @click="showAddDialog = true">录入成绩</el-button>
            <el-button type="danger" plain @click="handleBatchAdd">批量导入</el-button>
          </div>
        </div>
      </template>

      <!-- GPA概览 -->
      <div class="gpa-overview">
        <div class="gpa-display">
          <div class="gpa-number">{{ coursesData.gpa || '0.00' }}</div>
          <div class="gpa-label">当前GPA</div>
        </div>
        <div class="credits-display">
          <div class="credits-number">{{ coursesData.total_credits || '0' }}</div>
          <div class="credits-label">总学分</div>
        </div>
      </div>

      <el-divider />

      <!-- 课程列表 -->
      <el-table :data="coursesData.courses || []" stripe style="width: 100%">
        <el-table-column prop="course_name" label="课程名称" min-width="160" />
        <el-table-column prop="semester" label="学期" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.semester">{{ row.semester }}</span>
            <span v-else style="color:#cbd5e1">—</span>
          </template>
        </el-table-column>
        <el-table-column prop="credits" label="学分" width="70" align="center" />
        <el-table-column prop="score" label="成绩" width="70" align="center" />
        <el-table-column prop="grade" label="等级" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="getGradeType(row.grade)">{{ row.grade }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="gpa_points" label="绩点" width="70" align="center" />
        <el-table-column label="操作" width="90" align="center">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="(coursesData.courses || []).length === 0" class="empty-tip">
        <el-icon size="48" color="#ccc"><DocumentRemove /></el-icon>
        <p>暂无成绩记录，请点击"录入成绩"添加</p>
      </div>
    </el-card>

    <!-- 目标GPA测算 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <span>目标GPA测算</span>
      </template>

      <el-form :model="targetForm" label-width="120px" inline>
        <el-form-item label="目标GPA">
          <el-input-number v-model="targetForm.target_gpa" :min="0" :max="4" :precision="2" />
        </el-form-item>
        <el-form-item label="剩余学分">
          <el-input-number v-model="targetForm.remaining_credits" :min="0" :precision="1" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleCalculate">测算</el-button>
        </el-form-item>
      </el-form>

      <div v-if="targetResult" class="target-result">
        <el-alert
          :title="targetResult.is_achievable ? '目标可达' : '目标有风险'"
          :type="targetResult.is_achievable ? 'success' : 'warning'"
          :description="targetResult.message"
          show-icon
          :closable="false"
        />
        <el-descriptions :column="2" border style="margin-top: 16px;">
          <el-descriptions-item label="当前GPA">{{ targetResult.current_gpa }}</el-descriptions-item>
          <el-descriptions-item label="目标GPA">{{ targetResult.target_gpa }}</el-descriptions-item>
          <el-descriptions-item label="差距">{{ targetResult.gap }}</el-descriptions-item>
          <el-descriptions-item label="需要平均绩点">{{ targetResult.required_avg_gpa }}</el-descriptions-item>
          <el-descriptions-item label="需要平均分">{{ targetResult.required_avg_score }}分</el-descriptions-item>
          <el-descriptions-item label="是否可行">
            <el-tag :type="targetResult.is_achievable ? 'success' : 'danger'">
              {{ targetResult.is_achievable ? '可行' : '需努力' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>

    <!-- 录入成绩弹窗 -->
    <el-dialog v-model="showAddDialog" title="录入成绩" width="500px">
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="课程名称">
          <el-input v-model="addForm.course_name" placeholder="如：高等数学" />
        </el-form-item>
        <el-form-item label="学分">
          <el-input-number v-model="addForm.credits" :min="0.5" :max="10" :precision="1" />
        </el-form-item>
        <el-form-item label="成绩">
          <el-input-number v-model="addForm.score" :min="0" :max="100" :precision="0" />
        </el-form-item>
        <el-form-item label="学期">
          <el-select v-model="addForm.semester" placeholder="选择修读学期" style="width: 100%">
            <el-option v-for="s in semesterOptions" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleAdd">确定</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入弹窗 -->
    <el-dialog v-model="showBatchDialog" title="批量导入成绩" width="600px">
      <p style="margin-bottom: 12px; color: #999; font-size: 13px;">
        每行一门课程，格式：课程名称,学分,成绩[,学期]<br>
        示例：高等数学,5,90,第1学期
      </p>
      <el-input
        v-model="batchInput"
        type="textarea"
        :rows="8"
        placeholder="高等数学,5,90,第1学期&#10;大学英语,4,85,第1学期&#10;..."
      />
      <template #footer>
        <el-button @click="showBatchDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmBatchAdd">导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getCourses, addCourse, deleteCourse,
  batchAddCourses, calculateGPATarget
} from '../api/services'

const coursesData = ref({
  courses: [],
  gpa: null,
  total_credits: 0
})

const targetForm = reactive({
  target_gpa: 3.5,
  remaining_credits: 60
})

const targetResult = ref(null)

const showAddDialog = ref(false)
const showBatchDialog = ref(false)

const addForm = reactive({
  course_name: '',
  credits: 3,
  score: 80,
  semester: '第1学期'
})

const semesterOptions = [
  '第1学期', '第2学期', '第3学期', '第4学期',
  '第5学期', '第6学期', '第7学期', '第8学期'
]

const batchInput = ref('')

const fetchCourses = async () => {
  try {
    coursesData.value = await getCourses()
  } catch (error) {
    // 忽略
  }
}

const handleAdd = async () => {
  if (!addForm.course_name) {
    ElMessage.warning('请输入课程名称')
    return
  }
  try {
    await addCourse(addForm)
    ElMessage.success('录入成功')
    showAddDialog.value = false
    addForm.course_name = ''
    addForm.score = 80
    fetchCourses()
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确认删除这条成绩记录？', '提示', {
      type: 'warning'
    })
    await deleteCourse(id)
    ElMessage.success('删除成功')
    fetchCourses()
  } catch (error) {
    if (error !== 'cancel') {
      // 错误已在拦截器中处理
    }
  }
}

const handleBatchAdd = () => {
  showBatchDialog.value = true
}

const confirmBatchAdd = async () => {
  const lines = batchInput.value.trim().split('\n').filter(l => l.trim())
  if (lines.length === 0) {
    ElMessage.warning('请输入数据')
    return
  }

  const courses = []
  for (const line of lines) {
    const [course_name, credits, score, semester] = line.split(',').map(s => s.trim())
    if (!course_name || !credits || !score) {
      ElMessage.error('格式错误：' + line)
      return
    }
    courses.push({
      course_name,
      credits: parseFloat(credits),
      score: parseFloat(score),
      semester: semester || '第1学期'
    })
  }

  try {
    const res = await batchAddCourses({ courses })
    ElMessage.success(`成功录入${res.added_count}门课程`)
    showBatchDialog.value = false
    batchInput.value = ''
    fetchCourses()
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const handleCalculate = async () => {
  try {
    const result = await calculateGPATarget(targetForm)
    targetResult.value = {
      ...result,
      current_gpa: coursesData.value.gpa,
      target_gpa: targetForm.target_gpa
    }
    if (!result.is_achievable) {
      targetResult.value.message = `需要平均绩点${result.required_avg_gpa}，最高只能达到4.0，建议调整目标或增加学分`
    } else {
      targetResult.value.message = `当前GPA为${coursesData.value.gpa}，要达到${targetForm.target_gpa}，剩余课程平均需要${result.required_avg_gpa}绩点（约${result.required_avg_score}分）`
    }
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const getGradeType = (grade) => {
  const map = {
    'A': 'success', 'A-': 'success',
    'B+': 'primary', 'B': 'primary', 'B-': 'warning',
    'C+': 'warning', 'C': 'danger', 'C-': 'danger',
    'D': 'danger', 'F': 'danger'
  }
  return map[grade] || 'info'
}

onMounted(fetchCourses)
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

.gpa-overview {
  display: flex;
  gap: 30px;
  margin-bottom: 20px;
}

.gpa-display {
  text-align: center;
  padding: 20px 40px;
  background: linear-gradient(135deg, #1a73e8, #4a90e2);
  color: white;
  border-radius: 12px;
}

.gpa-number {
  font-size: 48px;
  font-weight: 700;
}

.gpa-label {
  font-size: 16px;
  opacity: 0.9;
  margin-top: 4px;
}

.credits-display {
  text-align: center;
  padding: 20px 40px;
  background: #f5f5f5;
  border-radius: 12px;
}

.credits-number {
  font-size: 36px;
  font-weight: 700;
  color: #333;
}

.credits-label {
  font-size: 16px;
  color: #666;
  margin-top: 4px;
}

.empty-tip {
  text-align: center;
  padding: 40px;
  color: #999;
}

.empty-tip p {
  margin-top: 12px;
}

.target-result {
  margin-top: 20px;
}
</style>
