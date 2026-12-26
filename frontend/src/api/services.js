import api from './index'

// ===== 认证接口 =====

/** 用户注册 */
export function register(data) {
  return api.post('/auth/register', data)
}

/** 用户登录 */
export function login(data) {
  return api.post('/auth/login', data)
}

/** 获取当前用户信息 */
export function getUserInfo() {
  return api.get('/auth/me')
}

/** 更新个人扩展信息 */
export function updateProfile(data) {
  return api.put('/auth/profile', data)
}

/** 创建目标 */
export function createGoal(data) {
  return api.post('/auth/goals', data)
}

/** 获取目标列表 */
export function getGoals() {
  return api.get('/auth/goals')
}


// ===== 课程绩点接口 =====

/** 录入单门课程成绩 */
export function addCourse(data) {
  return api.post('/courses/add', data)
}

/** 批量录入课程成绩 */
export function batchAddCourses(data) {
  return api.post('/courses/batch', data)
}

/** 获取用户所有课程成绩 */
export function getCourses() {
  return api.get('/courses/list')
}

/** 删除课程成绩 */
export function deleteCourse(courseId) {
  return api.delete(`/courses/${courseId}`)
}

/** 绩点目标测算 */
export function calculateGPATarget(data) {
  return api.post('/courses/gpa/target', data)
}


// ===== AI问答接口 =====

/** AI智能问答（支持多轮上下文） */
export function askQuestion(question, history) {
  return api.post('/qa/ask', { question, history })
}

/** 获取问答历史 */
export function getQAHistory() {
  return api.get('/qa/history')
}

/** 清空问答历史 */
export function clearQAHistory() {
  return api.delete('/qa/history')
}


// ===== 竞赛推荐接口 =====

/** 推荐适合的竞赛 */
export function recommendCompetitions(data) {
  return api.post('/competitions/recommend', data)
}

/** 获取竞赛库列表 */
export function getAllCompetitions(params) {
  return api.get('/competitions/list', { params })
}

/** 获取竞赛详情 */
export function getCompetitionDetail(compId) {
  return api.get(`/competitions/${compId}`)
}


// ===== 学业规划接口 =====

/** 生成学业规划 */
export function generatePlan() {
  return api.post('/plans/generate')
}

/** 获取规划列表 */
export function getPlans() {
  return api.get('/plans/list')
}

/** 获取规划详情 */
export function getPlanDetail(planId) {
  return api.get(`/plans/${planId}`)
}


// ===== 学业报告接口 =====

/** 生成学业报告 */
export function generateReport(planId) {
  return api.post(`/reports/generate?plan_id=${planId}`)
}

/** 获取报告列表 */
export function getReports() {
  return api.get('/reports/list')
}

/** 获取报告详情 */
export function getReportDetail(reportId) {
  return api.get(`/reports/${reportId}`)
}


// ===== 数据看板接口 =====

/** 获取学业数据看板 */
export function getDashboardOverview() {
  return api.get('/dashboard/overview')
}


// ===== 竞赛日历接口 =====

/** 获取竞赛日历 */
export function getCompetitionCalendar() {
  return api.get('/competitions/calendar')
}


// ===== 组队匹配接口 =====

/** 发布组队招募 */
export function createRecruit(data) {
  return api.post('/team/recruit', data)
}

/** 获取招募广场 */
export function getRecruits(params) {
  return api.get('/team/recruits', { params })
}

/** 获取我的招募 */
export function getMyRecruits() {
  return api.get('/team/my')
}

/** 关闭招募 */
export function closeRecruit(id) {
  return api.post(`/team/${id}/close`)
}

/** 删除招募 */
export function deleteRecruit(id) {
  return api.delete(`/team/${id}`)
}
