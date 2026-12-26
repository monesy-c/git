<template>
  <el-container class="layout">
    <!-- 侧边栏 -->
    <el-aside width="220px" class="sidebar">
      <div class="brand" @click="$router.push('/dashboard')">
        <div class="brand-logo">
          <el-icon><GraduationCap /></el-icon>
        </div>
        <div class="brand-text">
          <div class="brand-name">学途智导</div>
          <div class="brand-sub">AI学业规划助手</div>
        </div>
      </div>

      <el-menu
        :default-active="$route.path"
        router
        class="sidebar-menu"
        background-color="transparent"
        text-color="rgba(255,255,255,0.72)"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <span>学业看板</span>
        </el-menu-item>
        <el-menu-item index="/profile">
          <el-icon><User /></el-icon>
          <span>个人信息</span>
        </el-menu-item>
        <el-menu-item index="/courses">
          <el-icon><DataAnalysis /></el-icon>
          <span>绩点测算</span>
        </el-menu-item>
        <el-menu-item index="/qa">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI问答</span>
        </el-menu-item>
        <el-menu-item index="/competitions">
          <el-icon><Trophy /></el-icon>
          <span>竞赛导航</span>
        </el-menu-item>
        <el-menu-item index="/team">
          <el-icon><Connection /></el-icon>
          <span>组队匹配</span>
        </el-menu-item>
        <el-menu-item index="/plans">
          <el-icon><Document /></el-icon>
          <span>学业规划</span>
        </el-menu-item>
        <el-menu-item index="/reports">
          <el-icon><Notebook /></el-icon>
          <span>学业报告</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <span>学途智导 · 助力每一步成长</span>
      </div>
    </el-aside>

    <!-- 右侧主区域 -->
    <el-container class="right-container">
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ $route.meta.title || '学途智导' }}</span>
        </div>
        <div class="header-right">
          <span class="user-greeting">
            <el-icon><Avatar /></el-icon>
            你好，{{ userInfo.nickname || '同学' }}
          </span>
          <el-button link type="danger" @click="logout">
            <el-icon><SwitchButton /></el-icon>
            <span>退出</span>
          </el-button>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getUserInfo } from '../api/services'

const router = useRouter()
const userInfo = ref({})

const fetchUserInfo = async () => {
  try {
    const data = await getUserInfo()
    userInfo.value = data
    localStorage.setItem('userInfo', JSON.stringify(data))
  } catch (error) {
    const stored = JSON.parse(localStorage.getItem('userInfo') || '{}')
    userInfo.value = stored
  }
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  router.push('/login')
  ElMessage.success('已退出登录')
}

onMounted(fetchUserInfo)
</script>

<style scoped>
.layout {
  height: 100vh;
}

/* 侧边栏 */
.sidebar {
  background: linear-gradient(180deg, #1f2b5b 0%, #2d3a75 40%, #3a2f6b 100%);
  display: flex;
  flex-direction: column;
  color: #fff;
  overflow: hidden;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 22px 20px;
  cursor: pointer;
}

.brand-logo {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, #4a90e2, #7b5cf0);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  color: #fff;
  flex-shrink: 0;
}

.brand-name {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 1px;
}

.brand-sub {
  font-size: 12px;
  opacity: 0.7;
  margin-top: 2px;
}

.sidebar-menu {
  flex: 1;
  border-right: none;
  padding: 8px 10px;
}

.sidebar-menu :deep(.el-menu-item) {
  height: 46px;
  line-height: 46px;
  border-radius: 8px;
  margin-bottom: 4px;
}

.sidebar-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.08);
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #4a90e2, #7b5cf0);
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.4);
}

.sidebar-footer {
  padding: 16px 20px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  text-align: center;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

/* 头部 */
.right-container {
  background: #f0f2f7;
}

.header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  height: 60px;
  z-index: 1;
}

.page-title {
  font-size: 17px;
  font-weight: 600;
  color: #1f2937;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 18px;
}

.user-greeting {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #4b5563;
  font-size: 14px;
}

.main-content {
  padding: 20px;
  overflow-y: auto;
}
</style>
