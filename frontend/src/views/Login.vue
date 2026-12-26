<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <h1 class="logo">学途智导</h1>
        <p class="subtitle">AI学业规划与竞赛导航助手</p>
      </div>

      <el-form :model="loginForm" @submit.prevent="handleLogin" class="login-form">
        <el-form-item>
          <el-input
            v-model="loginForm.student_id"
            placeholder="请输入学号"
            size="large"
            clearable
          >
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            show-password
            @keyup.enter="handleLogin"
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-button
          type="primary"
          size="large"
          class="login-btn"
          :loading="loading"
          @click="handleLogin"
        >
          登录
        </el-button>

        <div class="login-footer">
          <span>还没有账号？</span>
          <router-link to="/register">立即注册</router-link>
        </div>
      </el-form>
    </div>

    <div class="login-features">
      <div class="feature-item">
        <el-icon><DataAnalysis /></el-icon>
        <span>智能绩点测算</span>
      </div>
      <div class="feature-item">
        <el-icon><ChatDotRound /></el-icon>
        <span>AI学业问答</span>
      </div>
      <div class="feature-item">
        <el-icon><Trophy /></el-icon>
        <span>竞赛精准推荐</span>
      </div>
      <div class="feature-item">
        <el-icon><Document /></el-icon>
        <span>个性化规划</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { login } from '../api/services'

const router = useRouter()
const loading = ref(false)

const loginForm = reactive({
  student_id: '',
  password: ''
})

const handleLogin = async () => {
  if (!loginForm.student_id || !loginForm.password) {
    ElMessage.warning('请填写完整信息')
    return
  }

  loading.value = true
  try {
    const res = await login(loginForm)
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('userInfo', JSON.stringify({
      user_id: res.user_id,
      nickname: res.nickname,
      school: res.school,
      major: res.major,
      grade: res.grade
    }))
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo {
  font-size: 32px;
  font-weight: 700;
  color: #1a73e8;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 14px;
  color: #666;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.login-btn {
  width: 100%;
  margin-top: 10px;
  background: #1a73e8;
  border-color: #1a73e8;
}

.login-btn:hover {
  background: #1557b0;
  border-color: #1557b0;
}

.login-footer {
  text-align: center;
  margin-top: 16px;
  font-size: 14px;
  color: #666;
}

.login-footer a {
  color: #1a73e8;
  text-decoration: none;
}

.login-footer a:hover {
  text-decoration: underline;
}

.login-features {
  display: flex;
  gap: 30px;
  margin-top: 40px;
  flex-wrap: wrap;
  justify-content: center;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: white;
  font-size: 13px;
}

.feature-item .el-icon {
  font-size: 24px;
}
</style>
