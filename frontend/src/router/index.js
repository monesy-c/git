import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/',
    component: () => import('../layout/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '学业看板' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/Profile.vue'),
        meta: { title: '个人信息' }
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('../views/Courses.vue'),
        meta: { title: '绩点测算' }
      },
      {
        path: 'qa',
        name: 'QA',
        component: () => import('../views/QA.vue'),
        meta: { title: 'AI问答' }
      },
      {
        path: 'competitions',
        name: 'Competitions',
        component: () => import('../views/Competitions.vue'),
        meta: { title: '竞赛导航' }
      },
      {
        path: 'team',
        name: 'Team',
        component: () => import('../views/Team.vue'),
        meta: { title: '组队匹配' }
      },
      {
        path: 'plans',
        name: 'Plans',
        component: () => import('../views/Plans.vue'),
        meta: { title: '学业规划' }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('../views/Reports.vue'),
        meta: { title: '学业报告' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：未登录跳转到登录页
router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || '学途智导'} - 学途智导`
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
