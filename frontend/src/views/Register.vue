<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <h1 class="logo">注册账号</h1>
        <p class="subtitle">填写真实信息，获得个性化学业规划</p>
      </div>

      <el-form :model="registerForm" @submit.prevent="handleRegister" class="register-form">
        <el-form-item>
          <el-input v-model="registerForm.student_id" placeholder="学号" size="large" clearable>
            <template #prefix><el-icon><User /></el-icon></template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-input v-model="registerForm.password" type="password" placeholder="密码（至少6位）" size="large" show-password>
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-input v-model="registerForm.nickname" placeholder="昵称" size="large" clearable>
            <template #prefix><el-icon><EditPen /></el-icon></template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-select v-model="registerForm.school" placeholder="选择学校" size="large" filterable allow-create>
            <el-option label="示例大学" value="示例大学" />
            <el-option label="示例大学2" value="示例大学2" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-input v-model="registerForm.major" placeholder="专业（如：计算机科学与技术）" size="large" clearable>
            <template #prefix><el-icon><Book /></el-icon></template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-select v-model="registerForm.grade" placeholder="年级" size="large">
            <el-option label="大一" :value="1" />
            <el-option label="大二" :value="2" />
            <el-option label="大三" :value="3" />
            <el-option label="大四" :value="4" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-input v-model="registerForm.class_name" placeholder="班级（选填）" size="large" clearable />
        </el-form-item>

        <el-button type="primary" size="large" class="register-btn" :loading="loading" @click="handleRegister">
          注册并登录
        </el-button>

        <div class="register-footer">
          <span>已有账号？</span>
          <router-link to="/login">去登录</router-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '../api/services'

const router = useRouter()
const loading = ref(false)

const registerForm = reactive({
  student_id: '',
  password: '',
  nickname: '',
  school: '',
  major: '',
  grade: null,
  class_name: ''
})

const handleRegister = async () => {
  if (!registerForm.student_id || !registerForm.password || !registerForm.nickname) {
    ElMessage.warning('请填写必填项')
    return
  }
  if (registerForm.password.length < 6) {
    ElMessage.warning('密码至少6位')
    return
  }

  loading.value = true
  try {
    const res = await register(registerForm)
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('userInfo', JSON.stringify({
      user_id: res.user_id,
      nickname: res.nickname,
      school: res.school,
      major: res.major,
      grade: res.grade
    }))
    ElMessage.success('注册成功，正在跳转...')
    router.push('/dashboard')
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  width: 100%;
  max-width: 480px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.register-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo {
  font-size: 28px;
  font-weight: 700;
  color: #1a73e8;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 14px;
  color: #666;
}

.register-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.register-btn {
  width: 100%;
  margin-top: 10px;
  background: #1a73e8;
  border-color: #1a73e8;
}

.register-btn:hover {
  background: #1557b0;
  border-color: #1557b0;
}

.register-footer {
  text-align: center;
  margin-top: 16px;
  font-size: 14px;
  color: #666;
}

.register-footer a {
  color: #1a73e8;
  text-decoration: none;
}

.register-footer a:hover {
  text-decoration: underline;
}
</style>
