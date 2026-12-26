<template>
  <div class="page-container">
    <el-card class="qa-card">
      <template #header>
        <div class="card-header">
          <span>AI学业问答</span>
          <el-button type="warning" plain size="small" @click="clearHistory">清空历史</el-button>
        </div>
      </template>

      <div class="qa-layout">
        <!-- 左侧：聊天区 -->
        <div class="chat-area">
          <div class="chat-messages" ref="messagesRef">
            <div
              v-for="msg in messages"
              :key="msg.id"
              class="message"
              :class="msg.role === 'user' ? 'message-user' : 'message-ai'"
            >
              <div class="message-avatar">
                <el-icon v-if="msg.role === 'user'"><User /></el-icon>
                <el-icon v-else><ChatDotRound /></el-icon>
              </div>
              <div class="message-content">
                <div v-if="msg.role === 'ai'" class="message-text markdown-body" v-html="renderMarkdown(msg.content)"></div>
                <div v-else class="message-text">{{ msg.content }}</div>
                <div v-if="msg.sources && msg.sources.length" class="message-sources">
                  <el-tag size="small" type="info" v-for="(src, i) in msg.sources" :key="i">
                    {{ src.title }}
                  </el-tag>
                </div>
              </div>
            </div>

            <!-- 加载中提示 -->
            <div v-if="loading" class="message message-ai">
              <div class="message-avatar"><el-icon><ChatDotRound /></el-icon></div>
              <div class="message-content">
                <div class="message-text typing">
                  <span class="dot"></span><span class="dot"></span><span class="dot"></span>
                </div>
              </div>
            </div>
          </div>

          <!-- 快捷问题 -->
          <div class="quick-questions">
            <el-tag
              v-for="q in quickQuestions"
              :key="q"
              class="quick-tag"
              @click="sendQuestion(q)"
            >
              {{ q }}
            </el-tag>
          </div>

          <!-- 输入区 -->
          <div class="chat-input">
            <el-input
              v-model="inputText"
              type="textarea"
              :rows="2"
              placeholder="输入你的问题，如：如何准备保研？"
              @keyup.enter.ctrl="handleSend"
            />
            <el-button type="primary" @click="handleSend" :loading="loading">发送</el-button>
          </div>
        </div>

        <!-- 右侧：历史 -->
        <div class="history-area">
          <div class="history-header">
            <span>历史记录</span>
          </div>
          <div class="history-list">
            <div
              v-for="item in historyList"
              :key="item.id"
              class="history-item"
              @click="loadHistoryItem(item)"
            >
              <div class="history-question">{{ item.question }}</div>
              <div class="history-time">{{ formatTime(item.created_at) }}</div>
            </div>
            <div v-if="historyList.length === 0" class="empty-history">
              暂无历史记录
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { marked } from 'marked'
import { askQuestion, getQAHistory, clearQAHistory } from '../api/services'

// 配置 marked，支持换行
marked.setOptions({ breaks: true, gfm: true })

const messagesRef = ref(null)
const inputText = ref('')
const loading = ref(false)

const messages = ref([
  {
    id: 0,
    role: 'ai',
    content: '你好！我是学途智导AI助手，可以帮你解答学业规划、竞赛选择、保研考研等问题。有什么想问的？'
  }
])

const historyList = ref([])

const quickQuestions = [
  '如何准备保研？',
  '大一新生怎么选课？',
  '推荐参加哪些竞赛？',
  'GPA怎么计算？',
  '考研什么时候开始准备？',
  '怎么找队友组队参赛？'
]

function renderMarkdown(text) {
  if (!text) return ''
  return marked.parse(text)
}

function buildHistory() {
  // 取最近若干条对话作为上下文（跳过开头的欢迎语）
  const recent = messages.value.slice(1).slice(-6)
  return recent.map(m => ({
    role: m.role === 'user' ? 'user' : 'assistant',
    content: m.content
  }))
}

const sendQuestion = async (question) => {
  const q = question || inputText.value.trim()
  if (!q) {
    ElMessage.warning('请输入问题')
    return
  }

  // 添加用户消息
  messages.value.push({
    id: Date.now(),
    role: 'user',
    content: q
  })

  inputText.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const res = await askQuestion(q, buildHistory())

    messages.value.push({
      id: Date.now() + 1,
      role: 'ai',
      content: res.answer,
      sources: res.sources
    })

    scrollToBottom()
  } catch (error) {
    ElMessage.error('请求失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const handleSend = () => {
  sendQuestion()
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const fetchHistory = async () => {
  try {
    historyList.value = await getQAHistory()
  } catch (error) {
    // 忽略
  }
}

const loadHistoryItem = (item) => {
  // 清空当前对话，加载历史问答
  messages.value = [
    { id: 0, role: 'ai', content: '以下是之前的对话记录：' },
    { id: 1, role: 'user', content: item.question },
    { id: 2, role: 'ai', content: item.answer }
  ]
  scrollToBottom()
}

const clearHistory = async () => {
  try {
    await ElMessageBox.confirm('确认清空所有历史记录？', '提示', {
      type: 'warning'
    })
    await clearQAHistory()
    historyList.value = []
    ElMessage.success('历史记录已清空')
  } catch (error) {
    if (error !== 'cancel') {
      // 忽略
    }
  }
}

const formatTime = (time) => {
  if (!time) return ''
  const d = new Date(time)
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`
}

onMounted(() => {
  fetchHistory()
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

.qa-layout {
  display: flex;
  gap: 20px;
  height: calc(100vh - 200px);
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #fafafa;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-user .message-avatar {
  background: #1a73e8;
  color: white;
}

.message-ai .message-avatar {
  background: #e8f5e9;
  color: #2e7d32;
}

.message-content {
  max-width: 70%;
}

.message-user .message-content {
  text-align: right;
}

.message-text {
  padding: 12px 16px;
  border-radius: 8px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.message-user .message-text {
  background: #1a73e8;
  color: white;
}

.message-ai .message-text {
  background: white;
  color: #333;
  border: 1px solid #e0e0e0;
}

.message-sources {
  margin-top: 8px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.message-user .message-sources {
  justify-content: flex-end;
}

.quick-questions {
  padding: 12px 20px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  border-top: 1px solid #e0e0e0;
  background: white;
}

.quick-tag {
  cursor: pointer;
}

.chat-input {
  padding: 12px 20px;
  display: flex;
  gap: 12px;
  border-top: 1px solid #e0e0e0;
  background: white;
}

.history-area {
  width: 280px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
}

.history-header {
  padding: 12px 16px;
  border-bottom: 1px solid #e0e0e0;
  font-weight: 600;
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.history-item {
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.history-item:hover {
  background: #f5f5f5;
}

.history-question {
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-time {
  font-size: 12px;
  color: #999;
}

.empty-history {
  text-align: center;
  color: #ccc;
  padding: 40px 0;
}

/* Markdown 渲染样式 */
.markdown-body :deep(p) {
  margin: 6px 0;
}
.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 20px;
  margin: 6px 0;
}
.markdown-body :deep(li) {
  margin: 3px 0;
}
.markdown-body :deep(strong) {
  color: #1a73e8;
}
.markdown-body :deep(code) {
  background: #f1f5f9;
  padding: 2px 5px;
  border-radius: 4px;
  font-size: 13px;
}

/* 输入中的打字动画 */
.typing {
  display: flex;
  align-items: center;
  gap: 4px;
}
.typing .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #94a3b8;
  animation: blink 1.2s infinite ease-in-out;
}
.typing .dot:nth-child(2) { animation-delay: 0.2s; }
.typing .dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink {
  0%, 80%, 100% { opacity: 0.3; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-3px); }
}
</style>
