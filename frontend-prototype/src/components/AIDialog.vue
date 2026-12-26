<template>
  <div>
    <!-- 触发按钮 -->
    <el-button type="primary" round @click="visible = true">
      <el-icon><ChatDotRound /></el-icon>
      AI智能问答
    </el-button>

    <!-- 弹窗 -->
    <el-dialog
      v-model="visible"
      title="AI智能问答"
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="chat-container">
        <!-- 消息列表 -->
        <div ref="messageListRef" class="message-list">
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            class="message"
            :class="msg.role"
          >
            <div class="avatar">
              <el-icon v-if="msg.role === 'user'"><User /></el-icon>
              <el-icon v-else><Service /></el-icon>
            </div>
            <div class="content">
              <p>{{ msg.content }}</p>
            </div>
          </div>
        </div>

        <!-- 快捷问题 -->
        <div class="quick-questions" v-if="messages.length <= 1">
          <p class="quick-title">你可以问我：</p>
          <div class="quick-list">
            <el-tag
              v-for="q in quickQuestions"
              :key="q"
              class="quick-tag"
              @click="askQuick(q)"
            >
              {{ q }}
            </el-tag>
          </div>
        </div>

        <!-- 输入区 -->
        <div class="input-area">
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="2"
            placeholder="输入你的问题，按Enter发送"
            @keydown.enter="handleSend"
          />
          <el-button type="primary" @click="handleSend" :loading="loading" class="send-btn">
            发送
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { quickQuestions } from '../mock/data'

const visible = ref(false)
const inputText = ref('')
const loading = ref(false)
const messageListRef = ref(null)

const messages = ref([
  {
    role: 'assistant',
    content: '你好！我是学途智导AI助手。你可以问我关于保研、竞赛、选课、学业规划的问题，我会结合你的情况给出建议。'
  }
])

// Mock回答
const mockAnswers = {
  '保研': '保研一般要求绩点达到3.0以上，部分学校或专业要求3.5+。建议关注本校保研政策，通常包括：成绩排名（占70%-80%）、竞赛获奖、论文发表、社会实践等综合评价。建议从大二开始关注并准备，保持成绩排名在专业前30%。',
  '竞赛': '根据你的专业和兴趣，建议考虑：\n1. 全国大学生程序设计竞赛（CCPC）- 算法方向，含金量高\n2. 中国高校计算机大赛 - 团体赛，适合组队\n3. 数学建模竞赛 - 应用数学能力\n4. 互联网+创新创业大赛 - 如果有创业想法\n建议选择1-2个重点准备，避免贪多。',
  '绩点': '国内一般采用4.0绩点制：\n90-100分 = 4.0（A）\n85-89分 = 3.7（A-）\n82-84分 = 3.3（B+）\n78-81分 = 3.0（B）\n75-77分 = 2.7（B-）\n72-74分 = 2.3（C+）\n68-71分 = 2.0（C）\n64-67分 = 1.5（C-）\n60-63分 = 1.0（D）\n<60分 = 0（F）\nGPA = Σ(课程绩点×学分) / Σ总学分',
  '选课': '选课建议：\n1. 必修课优先，确保不挂科\n2. 适当选择感兴趣或对未来有帮助的选修课\n3. 注意学分分布，避免某学期过重\n4. 关注课程评价，避免"名师杀手"课\n5. 大一大二多尝试，大三开始聚焦方向',
  '考研': '考研准备建议：\n1. 大三开始系统复习\n2. 确定目标院校和专业，了解报录比\n3. 英语、数学、专业课是重点\n4. 关注目标院校的考研政策和导师信息\n5. 建议提前联系目标导师'
}

const askQuick = (question) => {
  inputText.value = question
  handleSend()
}

const handleSend = () => {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true

  // 模拟AI回答延迟
  setTimeout(() => {
    let answer = '这个问题我暂时没有专业的答案。你可以问我关于保研、绩点、竞赛、选课、考研、实习等相关问题。'

    // 查找匹配的关键词
    for (const [keyword, content] of Object.entries(mockAnswers)) {
      if (text.includes(keyword)) {
        answer = content
        break
      }
    }

    messages.value.push({ role: 'assistant', content: answer })
    loading.value = false

    // 滚动到底部
    nextTick(() => {
      if (messageListRef.value) {
        messageListRef.value.scrollTop = messageListRef.value.scrollHeight
      }
    })
  }, 800)
}
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 450px;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 12px;
}

.message {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
  max-width: 85%;
}

.message.user {
  flex-direction: row-reverse;
  margin-left: auto;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 18px;
}

.message.user .avatar {
  background: var(--primary);
  color: white;
}

.message.assistant .avatar {
  background: #e8f2ff;
  color: var(--primary);
}

.content {
  padding: 10px 14px;
  border-radius: 8px;
  line-height: 1.6;
  font-size: 14px;
  white-space: pre-wrap;
}

.message.user .content {
  background: var(--primary);
  color: white;
}

.message.assistant .content {
  background: white;
  border: 1px solid var(--border);
}

.quick-questions {
  margin-bottom: 12px;
  padding: 12px;
  background: #f0f5ff;
  border-radius: 8px;
}

.quick-title {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.quick-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.quick-tag {
  cursor: pointer;
  transition: all 0.2s;
}

.quick-tag:hover {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

.input-area {
  display: flex;
  gap: 10px;
}

.send-btn {
  flex-shrink: 0;
}
</style>
