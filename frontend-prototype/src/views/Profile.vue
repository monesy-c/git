<template>
  <div class="container">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="logo">
        <span class="logo-icon">学</span>
        <span class="logo-text">学途智导</span>
      </div>
      <el-menu mode="horizontal" :default-active="'/profile'" router class="nav-menu">
        <el-menu-item index="/profile">个人信息</el-menu-item>
        <el-menu-item index="/report">学业报告</el-menu-item>
        <el-menu-item index="/competitions">竞赛推荐</el-menu-item>
      </el-menu>
      <AIDialog />
    </div>

    <!-- 表单卡片 -->
    <div class="card">
      <h2 class="card-title">个人信息录入</h2>
      <p class="card-desc">填写真实信息，获得个性化的学业规划建议</p>

      <el-form :model="form" label-width="120px" class="profile-form">
        <!-- 基本信息 -->
        <el-divider content-position="left">基本信息</el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" required>
              <el-input v-model="form.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="学校" required>
              <el-select v-model="form.school" placeholder="选择学校" style="width: 100%">
                <el-option label="示例大学" value="示例大学" />
                <el-option label="示范科技大学" value="示范科技大学" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学院" required>
              <el-input v-model="form.college" placeholder="请输入学院" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="专业" required>
              <el-select v-model="form.major" placeholder="选择专业" style="width: 100%" filterable allow-create>
                <el-option label="计算机科学与技术" value="计算机科学与技术" />
                <el-option label="软件工程" value="软件工程" />
                <el-option label="人工智能" value="人工智能" />
                <el-option label="数据科学与大数据技术" value="数据科学与大数据技术" />
                <el-option label="电子信息工程" value="电子信息工程" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="年级" required>
              <el-select v-model="form.grade" placeholder="选择年级" style="width: 100%">
                <el-option label="大一" value="大一" />
                <el-option label="大二" value="大二" />
                <el-option label="大三" value="大三" />
                <el-option label="大四" value="大四" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="当前学期">
              <el-input v-model="form.semester" placeholder="如：2026-2027-1" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 学业信息 -->
        <el-divider content-position="left">学业信息</el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="当前绩点(GPA)">
              <el-input-number v-model="form.gpa" :min="0" :max="4" :precision="2" placeholder="如 3.50" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="已修学分">
              <el-input-number v-model="form.totalCredits" :min="0" :precision="1" placeholder="如 60.0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 目标信息 -->
        <el-divider content-position="left">目标信息</el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="目标绩点">
              <el-input-number v-model="form.targetGpa" :min="0" :max="4" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="毕业去向" required>
              <el-radio-group v-model="form.postGradPlan">
                <el-radio-button label="保研" />
                <el-radio-button label="考研" />
                <el-radio-button label="就业" />
                <el-radio-button label="留学" />
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="目标院校">
              <el-input v-model="form.targetSchool" placeholder="如：浙江大学" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标专业">
              <el-input v-model="form.targetMajor" placeholder="如：人工智能" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 兴趣与技能 -->
        <el-divider content-position="left">兴趣与技能</el-divider>

        <el-form-item label="兴趣方向">
          <el-select v-model="form.interests" multiple placeholder="选择兴趣方向" style="width: 100%">
            <el-option label="人工智能/机器学习" value="人工智能" />
            <el-option label="软件开发" value="软件开发" />
            <el-option label="数据分析" value="数据分析" />
            <el-option label="产品设计" value="产品设计" />
            <el-option label="创业管理" value="创业管理" />
            <el-option label="学术研究" value="学术研究" />
            <el-option label="网络安全" value="网络安全" />
          </el-select>
        </el-form-item>

        <el-form-item label="技能标签">
          <el-input v-model="form.skills" type="textarea" :rows="2" placeholder="用逗号分隔，如：Python,机器学习,数据分析,Java" />
        </el-form-item>

        <el-form-item label="个人简介">
          <el-input v-model="form.bio" type="textarea" :rows="3" placeholder="简单介绍自己的学习情况、优势和不足" />
        </el-form-item>

        <!-- 提交按钮 -->
        <el-form-item>
          <el-button type="primary" size="large" @click="handleSubmit" class="submit-btn">
            保存并生成规划
          </el-button>
          <el-button size="large" @click="handleReset" class="reset-btn">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import AIDialog from '../components/AIDialog.vue'
import { profileFormData } from '../mock/data'

const router = useRouter()

const form = reactive({ ...profileFormData })

const handleSubmit = () => {
  // 简单验证
  if (!form.name) {
    ElMessage.warning('请输入姓名')
    return
  }
  if (!form.school) {
    ElMessage.warning('请选择学校')
    return
  }
  if (!form.major) {
    ElMessage.warning('请选择专业')
    return
  }
  if (!form.grade) {
    ElMessage.warning('请选择年级')
    return
  }

  ElMessageBox.confirm('确认保存信息并生成学业规划？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'info'
  }).then(() => {
    ElMessage.success('保存成功，正在跳转到学业报告页...')
    setTimeout(() => {
      router.push('/report')
    }, 1000)
  }).catch(() => {
    // 取消
  })
}

const handleReset = () => {
  ElMessageBox.confirm('确认清空所有填写内容？', '提示', {
    confirmButtonText: '清空',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    Object.assign(form, profileFormData)
    ElMessage.success('已清空')
  }).catch(() => {
    // 取消
  })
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

.card-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--primary-dark);
  margin-bottom: 6px;
}

.card-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 24px;
}

.profile-form {
  max-width: 800px;
}

.submit-btn {
  width: 180px;
}

.reset-btn {
  margin-left: 10px;
}
</style>
