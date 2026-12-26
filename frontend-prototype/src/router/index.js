import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/profile' },
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { title: '个人信息录入' } },
  { path: '/report', name: 'Report', component: () => import('../views/Report.vue'), meta: { title: '学业规划报告' } },
  { path: '/competitions', name: 'Competitions', component: () => import('../views/Competitions.vue'), meta: { title: '竞赛推荐' } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
