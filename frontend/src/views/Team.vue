<template>
  <div class="team-page">
    <el-card shadow="never" class="panel">
      <template #header>
        <div class="panel-header">
          <div class="header-left">
            <span class="panel-title">组队匹配</span>
            <span class="sub">找队友一起参赛、做项目，让竞赛不再孤军奋战</span>
          </div>
          <el-button type="primary" @click="publishVisible = true">
            <el-icon><Plus /></el-icon> 发布招募
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 招募广场 -->
        <el-tab-pane label="招募广场" name="square">
          <div class="filter-bar">
            <el-select v-model="filterCategory" placeholder="方向类别" clearable style="width: 160px" @change="fetchRecruits">
              <el-option label="算法/编程" value="算法/编程" />
              <el-option label="前端/开发" value="前端/开发" />
              <el-option label="设计/UI" value="设计/UI" />
              <el-option label="文案/路演" value="文案/路演" />
              <el-option label="数据分析" value="数据分析" />
              <el-option label="市场/运营" value="市场/运营" />
              <el-option label="其他" value="其他" />
            </el-select>
            <el-input
              v-model="keyword"
              placeholder="搜索竞赛或标题"
              clearable
              style="width: 220px"
              @keyup.enter="fetchRecruits"
              @clear="fetchRecruits"
            />
            <el-button @click="fetchRecruits">搜索</el-button>
          </div>

          <div v-if="recruits.length" class="recruit-grid">
            <div v-for="r in recruits" :key="r.id" class="recruit-card">
              <div class="recruit-top">
                <span class="recruit-title">{{ r.title }}</span>
                <el-tag size="small" :type="r.status === 'open' ? 'success' : 'info'">
                  {{ r.status === 'open' ? '招募中' : '已结束' }}
                </el-tag>
              </div>
              <div class="recruit-meta">
                <el-tag v-if="r.competition_name" size="small" type="warning">{{ r.competition_name }}</el-tag>
                <el-tag v-if="r.category" size="small">{{ r.category }}</el-tag>
                <span class="need-count">需要 {{ r.need_count }} 人</span>
              </div>
              <p class="recruit-desc">{{ r.description || '暂无描述' }}</p>
              <div v-if="r.skills" class="recruit-skills">
                <span class="skills-label">技能要求：</span>{{ r.skills }}
              </div>
              <div class="recruit-owner">
                <el-icon><User /></el-icon>
                <span>{{ r.owner?.nickname || '匿名' }}</span>
                <span v-if="r.owner?.major">· {{ r.owner.major }}</span>
                <span v-if="r.owner?.grade">· {{ ['', '大一', '大二', '大三', '大四'][r.owner.grade] }}</span>
                <span class="recruit-time">{{ formatTime(r.created_at) }}</span>
              </div>
              <div v-if="r.contact" class="recruit-contact">
                <el-icon><Phone /></el-icon> 联系方式：{{ r.contact }}
              </div>
            </div>
          </div>
          <div v-else class="empty-tip">
            <el-icon size="44" color="#ccc"><Connection /></el-icon>
            <p>暂无招募信息，快来发布第一条吧</p>
          </div>
        </el-tab-pane>

        <!-- 我的招募 -->
        <el-tab-pane label="我的招募" name="mine">
          <el-table :data="myRecruits" stripe>
            <el-table-column prop="title" label="标题" min-width="180" />
            <el-table-column prop="competition_name" label="目标竞赛" width="160" />
            <el-table-column prop="category" label="方向" width="110" />
            <el-table-column prop="need_count" label="需要人数" width="90" align="center" />
            <el-table-column prop="status" label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'open' ? 'success' : 'info'">
                  {{ row.status === 'open' ? '招募中' : '已结束' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="160" align="center">
              <template #default="{ row }">
                <el-button v-if="row.status === 'open'" size="small" type="warning" @click="handleClose(row.id)">结束</el-button>
                <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!myRecruits.length" class="empty-tip">
            <p>你还没有发布过招募</p>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 发布招募弹窗 -->
    <el-dialog v-model="publishVisible" title="发布组队招募" width="560px">
      <el-form :model="publishForm" label-width="90px">
        <el-form-item label="招募标题" required>
          <el-input v-model="publishForm.title" placeholder="如：招募一名前端开发一起参加三创赛" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="目标竞赛">
          <el-input v-model="publishForm.competition_name" placeholder="如：互联网+创新创业大赛（选填）" />
        </el-form-item>
        <el-form-item label="方向类别">
          <el-select v-model="publishForm.category" placeholder="选择方向" style="width: 100%">
            <el-option label="算法/编程" value="算法/编程" />
            <el-option label="前端/开发" value="前端/开发" />
            <el-option label="设计/UI" value="设计/UI" />
            <el-option label="文案/路演" value="文案/路演" />
            <el-option label="数据分析" value="数据分析" />
            <el-option label="市场/运营" value="市场/运营" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="需要人数">
          <el-input-number v-model="publishForm.need_count" :min="1" :max="20" />
        </el-form-item>
        <el-form-item label="技能要求">
          <el-input v-model="publishForm.skills" placeholder="如：熟悉 Vue、有项目经验" />
        </el-form-item>
        <el-form-item label="招募描述">
          <el-input v-model="publishForm.description" type="textarea" :rows="3" placeholder="介绍一下项目/竞赛情况和期望队友" />
        </el-form-item>
        <el-form-item label="联系方式">
          <el-input v-model="publishForm.contact" placeholder="QQ / 微信 / 手机号" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="publishVisible = false">取消</el-button>
        <el-button type="primary" :loading="publishing" @click="handlePublish">发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getRecruits, getMyRecruits, createRecruit, closeRecruit, deleteRecruit } from '../api/services'

const activeTab = ref('square')
const filterCategory = ref('')
const keyword = ref('')
const recruits = ref([])
const myRecruits = ref([])
const publishVisible = ref(false)
const publishing = ref(false)

const publishForm = reactive({
  title: '',
  competition_name: '',
  category: '',
  need_count: 1,
  skills: '',
  description: '',
  contact: ''
})

const fetchRecruits = async () => {
  try {
    const params = {}
    if (filterCategory.value) params.category = filterCategory.value
    if (keyword.value) params.keyword = keyword.value
    const res = await getRecruits(params)
    recruits.value = res.recruits || []
  } catch (error) {
    // 忽略
  }
}

const fetchMyRecruits = async () => {
  try {
    myRecruits.value = await getMyRecruits()
  } catch (error) {
    // 忽略
  }
}

const handlePublish = async () => {
  if (!publishForm.title.trim()) {
    ElMessage.warning('请填写招募标题')
    return
  }
  publishing.value = true
  try {
    await createRecruit(publishForm)
    ElMessage.success('发布成功')
    publishVisible.value = false
    Object.assign(publishForm, {
      title: '', competition_name: '', category: '', need_count: 1,
      skills: '', description: '', contact: ''
    })
    fetchRecruits()
    fetchMyRecruits()
  } catch (error) {
    // 忽略
  } finally {
    publishing.value = false
  }
}

const handleClose = async (id) => {
  try {
    await ElMessageBox.confirm('确认结束这条招募？', '提示', { type: 'warning' })
    await closeRecruit(id)
    ElMessage.success('已结束')
    fetchMyRecruits()
    fetchRecruits()
  } catch (error) {
    if (error !== 'cancel') { /* 忽略 */ }
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确认删除这条招募？', '提示', { type: 'warning' })
    await deleteRecruit(id)
    ElMessage.success('已删除')
    fetchMyRecruits()
  } catch (error) {
    if (error !== 'cancel') { /* 忽略 */ }
  }
}

const formatTime = (time) => {
  if (!time) return ''
  const d = new Date(time)
  return `${d.getMonth() + 1}月${d.getDate()}日`
}

onMounted(() => {
  fetchRecruits()
  fetchMyRecruits()
})
</script>

<style scoped>
.panel {
  border-radius: 12px;
  border: none;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.sub {
  font-size: 13px;
  color: #94a3b8;
}

.filter-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.recruit-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
}

.recruit-card {
  border: 1px solid #eef1f6;
  border-radius: 10px;
  padding: 16px;
  transition: all 0.2s;
}

.recruit-card:hover {
  border-color: #4a90e2;
  box-shadow: 0 6px 16px rgba(74, 144, 226, 0.12);
}

.recruit-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.recruit-title {
  font-size: 15px;
  font-weight: 600;
  color: #1f2937;
}

.recruit-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}

.need-count {
  margin-left: auto;
  font-size: 13px;
  color: #4a90e2;
  font-weight: 500;
}

.recruit-desc {
  font-size: 13px;
  color: #64748b;
  line-height: 1.6;
  margin-bottom: 10px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.recruit-skills {
  font-size: 13px;
  color: #64748b;
  margin-bottom: 12px;
  padding: 8px 10px;
  background: #f8fafc;
  border-radius: 6px;
}

.skills-label {
  color: #94a3b8;
}

.recruit-owner {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #64748b;
  padding-top: 12px;
  border-top: 1px solid #f1f5f9;
}

.recruit-time {
  margin-left: auto;
  color: #94a3b8;
  font-size: 12px;
}

.recruit-contact {
  margin-top: 10px;
  font-size: 13px;
  color: #4a90e2;
  display: flex;
  align-items: center;
  gap: 6px;
}

.empty-tip {
  text-align: center;
  color: #cbd5e1;
  padding: 40px 0;
}

.empty-tip p {
  margin-top: 10px;
  font-size: 14px;
}
</style>
