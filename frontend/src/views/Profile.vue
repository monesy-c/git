<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>个人信息录入</span>
          <el-button type="primary" @click="handleSave">保存信息</el-button>
        </div>
      </template>

      <el-form :model="profileForm" label-width="120px" class="profile-form">
        <el-row :gutter="30">
          <el-col :span="12">
            <el-form-item label="当前GPA">
              <el-input-number v-model="profileForm.gpa" :min="0" :max="4" :precision="2" placeholder="如 3.5" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="已修学分">
              <el-input-number v-model="profileForm.total_credits" :min="0" :precision="1" placeholder="如 60" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="30">
          <el-col :span="12">
            <el-form-item label="毕业要求学分">
              <el-input-number v-model="profileForm.required_credits" :min="0" :precision="1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="剩余学分">
              <span class="remaining-credits">
                {{ (profileForm.required_credits - profileForm.total_credits).toFixed(1) }}
              </span>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="毕业去向">
          <el-radio-group v-model="profileForm.post_grad_plan">
            <el-radio label="保研">保研</el-radio>
            <el-radio label="考研">考研</el-radio>
            <el-radio label="就业">就业</el-radio>
            <el-radio label="留学">留学</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-row :gutter="30">
          <el-col :span="12">
            <el-form-item label="目标院校">
              <el-input v-model="profileForm.target_school" placeholder="如：北京大学" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标专业">
              <el-input v-model="profileForm.target_major" placeholder="如：计算机科学与技术" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="兴趣方向">
          <el-select v-model="profileForm.interest_areas" multiple placeholder="选择兴趣方向" style="width: 100%">
            <el-option label="人工智能/机器学习" value="人工智能" />
            <el-option label="软件开发" value="软件开发" />
            <el-option label="数据分析" value="数据分析" />
            <el-option label="产品设计" value="产品设计" />
            <el-option label="创业管理" value="创业管理" />
            <el-option label="学术研究" value="学术研究" />
            <el-option label="市场营销" value="市场营销" />
            <el-option label="金融投资" value="金融投资" />
          </el-select>
        </el-form-item>

        <el-form-item label="技能标签">
          <el-input v-model="profileForm.skills" placeholder="用逗号分隔，如：Python,机器学习,数据分析" />
        </el-form-item>

        <el-form-item label="个人简介">
          <el-input v-model="profileForm.bio" type="textarea" :rows="4" placeholder="简单介绍自己..." />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <span>目标设置</span>
      </template>

      <el-form :model="goalForm" label-width="120px">
        <el-form-item label="目标类型">
          <el-select v-model="goalForm.type" placeholder="选择目标类型" style="width: 200px">
            <el-option label="保研目标" value="保研" />
            <el-option label="考研目标" value="考研" />
            <el-option label="就业目标" value="就业" />
            <el-option label="竞赛目标" value="竞赛" />
          </el-select>
        </el-form-item>

        <el-form-item label="目标描述">
          <el-input v-model="goalForm.description" type="textarea" :rows="3" placeholder="描述你的目标..." />
        </el-form-item>

        <el-row :gutter="30">
          <el-col :span="12">
            <el-form-item label="目标GPA">
              <el-input-number v-model="goalForm.target_gpa" :min="0" :max="4" :precision="2" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-rate v-model="goalForm.priority" :max="5" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item>
          <el-button type="primary" @click="handleSaveGoal">添加目标</el-button>
        </el-form-item>
      </el-form>

      <el-divider>我的目标</el-divider>

      <div class="goal-list">
        <div v-for="goal in goals" :key="goal.id" class="goal-item">
          <el-tag :type="getGoalType(goal.type)">{{ goal.type }}</el-tag>
          <span>{{ goal.description }}</span>
          <span v-if="goal.target_gpa" class="goal-gpa">目标GPA: {{ goal.target_gpa }}</span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { updateProfile, createGoal, getGoals, getUserInfo } from '../api/services'

const profileForm = reactive({
  gpa: null,
  total_credits: 0,
  required_credits: 160,
  post_grad_plan: null,
  target_school: '',
  target_major: '',
  interest_areas: [],
  skills: '',
  bio: ''
})

const goalForm = reactive({
  type: '',
  description: '',
  target_gpa: null,
  priority: 3
})

const goals = ref([])

const fetchProfile = async () => {
  try {
    const data = await getUserInfo()
    const p = data.profile || {}
    Object.assign(profileForm, {
      gpa: p.gpa ?? null,
      total_credits: p.total_credits ?? 0,
      required_credits: p.required_credits ?? 160,
      post_grad_plan: p.post_grad_plan ?? null,
      target_school: p.target_school ?? '',
      target_major: p.target_major ?? '',
      interest_areas: p.interest_area ? p.interest_area.split(',') : [],
      skills: p.skills ?? '',
      bio: p.bio ?? ''
    })
  } catch (error) {
    // 忽略
  }
}

const handleSave = async () => {
  try {
    const data = { ...profileForm }
    data.interest_area = profileForm.interest_areas.join(',')
    await updateProfile(data)
    ElMessage.success('信息保存成功')
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const handleSaveGoal = async () => {
  if (!goalForm.type) {
    ElMessage.warning('请选择目标类型')
    return
  }
  try {
    await createGoal(goalForm)
    ElMessage.success('目标创建成功')
    goalForm.description = ''
    goalForm.target_gpa = null
    fetchGoals()
  } catch (error) {
    // 错误已在拦截器中处理
  }
}

const fetchGoals = async () => {
  try {
    goals.value = await getGoals()
  } catch (error) {
    // 忽略
  }
}

const getGoalType = (type) => {
  const map = { '保研': 'success', '考研': 'warning', '就业': 'info', '竞赛': 'danger' }
  return map[type] || 'primary'
}

onMounted(() => {
  fetchProfile()
  fetchGoals()
})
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

.profile-form {
  max-width: 800px;
}

.remaining-credits {
  font-size: 18px;
  font-weight: 600;
  color: #1a73e8;
}

.goal-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.goal-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f5f5f5;
  border-radius: 8px;
}

.goal-gpa {
  margin-left: auto;
  color: #666;
  font-size: 14px;
}
</style>
