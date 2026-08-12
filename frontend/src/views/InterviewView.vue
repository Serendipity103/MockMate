<template>
  <div class="interview-view">
    <!-- 面试未开始：配置区 -->
    <div v-if="!store.interviewActive && !interviewEnded" class="interview-setup">
      <div class="card-wrapper setup-card">
        <h2>
          <el-icon><VideoCamera /></el-icon>
          模拟面试
        </h2>
        <p class="setup-desc">AI 面试官将根据你的选择，进行多轮模拟面试。支持追问和纠错。</p>

        <el-form :model="interviewConfig" label-width="100px" class="setup-form">
          <el-form-item label="面试方向">
            <el-select v-model="interviewConfig.direction" style="width: 240px">
              <el-option
                v-for="d in directions"
                :key="d"
                :label="d"
                :value="d"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="难度">
            <el-radio-group v-model="interviewConfig.difficulty">
              <el-radio-button value="易">易</el-radio-button>
              <el-radio-button value="中">中</el-radio-button>
              <el-radio-button value="难">难</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="题目数量">
            <el-slider
              v-model="interviewConfig.total_questions"
              :min="5"
              :max="20"
              :step="1"
              show-stops
              style="width: 240px"
            />
            <span class="slider-value">{{ interviewConfig.total_questions }} 道</span>
          </el-form-item>
          <el-form-item label="追问上限">
            <el-input-number
              v-model="interviewConfig.max_follow_ups"
              :min="0"
              :max="5"
              size="small"
            />
            <span class="form-hint">次/题</span>
          </el-form-item>
          <el-form-item label="自我介绍">
            <el-switch v-model="interviewConfig.skip_intro" active-text="跳过" inactive-text="保留" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="large" @click="startInterview(interviewConfig)">
              <el-icon><VideoPlay /></el-icon>
              开始面试
            </el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>

    <!-- 面试进行中 -->
    <div v-else-if="store.interviewActive" class="interview-active">
      <!-- 顶部状态栏 -->
      <div class="interview-topbar card-wrapper">
        <div class="status-section">
          <span class="status-dot" :class="'status-' + store.interviewState.toLowerCase()"></span>
          <span class="status-text">{{ stateLabel }}</span>
        </div>
        <div class="progress-section">
          <el-progress
            :percentage="progressPercent"
            :color="'#409eff'"
            :stroke-width="8"
          />
          <span class="progress-label">第 {{ currentIndex }}/{{ interviewConfig.total_questions }} 题</span>
        </div>
        <div class="actions-section">
          <el-button size="small" type="warning" @click="handleExit">
            退出面试
          </el-button>
        </div>
      </div>

      <!-- 对话区 -->
      <div class="interview-chat" ref="chatContainer">
        <div
          v-for="(msg, idx) in store.interviewMessages"
          :key="idx"
          class="message-bubble"
          :class="msg.role === 'user' ? 'message-user' : 'message-ai'"
        >
          <div class="msg-content" v-html="formatMessage(msg.content)"></div>
          <div class="msg-time">{{ formatTime(msg.time) }}</div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="interview-input">
        <el-input
          v-model="userAnswer"
          type="textarea"
          :rows="3"
          placeholder="输入你的回答..."
          :disabled="isThinking"
          @keydown.enter="handleEnterKey"
          resize="none"
        />
        <el-button
          type="primary"
          :loading="isThinking"
          :disabled="!userAnswer.trim()"
          @click="handleSubmit"
          style="margin-top: 8px; align-self: flex-end;"
        >
          {{ isThinking ? 'AI 评判中...' : '提交回答' }}
        </el-button>
      </div>
    </div>

    <!-- 面试结束 -->
    <div v-if="interviewEnded" class="interview-ended card-wrapper">
      <h2>面试结束</h2>
      <div class="score-display">
        <div class="score-circle">
          <span class="score-number">{{ store.interviewScore }}</span>
          <span class="score-unit">分</span>
        </div>
        <div class="completion-rate">
          完成率：{{ store.interviewCompletionRate }}%
        </div>
      </div>
      <div class="end-actions">
        <el-button type="primary" @click="handleArchive">归档面试结果</el-button>
        <el-button @click="handleRestart">重新开始</el-button>
      </div>
    </div>


  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, nextTick, onMounted } from 'vue'
import { VideoCamera, VideoPlay } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores'
import { startInterview, submitAnswer } from '@/utils/bridge'

const store = useAppStore()

const directions = ['综合', 'AI/LLM', 'Python', '数据库', '算法', '计算机网络', '操作系统']

const interviewConfig = reactive({
  direction: 'AI/LLM',
  difficulty: '中',
  total_questions: 10,
  max_follow_ups: 2,
  context_window: 3,
  skip_intro: false,
})

const userAnswer = ref('')
const isThinking = ref(false)
const interviewEnded = ref(false)
const chatContainer = ref<HTMLElement>()

const currentIndex = computed(() => {
  // 从消息中推断当前题号
  return Math.ceil(store.interviewMessages.filter((m: any) => m.role === 'ai').length / 2)
})

const progressPercent = computed(() => {
  return Math.min(Math.round((currentIndex.value / interviewConfig.total_questions) * 100), 100)
})

const stateLabel = computed(() => {
  const labels: Record<string, string> = {
    IDLE: '空闲',
    QUESTION: '出题中',
    JUDGE: '评判中',
    FOLLOW_UP: '追问中',
    CORRECT: '纠错中',
    SCORING: '评分中',
    FINISHED: '面试结束',
  }
  return labels[store.interviewState] || store.interviewState
})

function handleEnterKey(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
  // Shift+Enter → 让默认行为（换行）通过
}

function handleSubmit() {
  if (!userAnswer.value.trim() || isThinking.value) return
  isThinking.value = true
  store.interviewState = 'JUDGE'
  submitAnswer(userAnswer.value.trim())
  userAnswer.value = ''
  scrollToBottom()

  // 轮询状态
  const checkInterval = setInterval(() => {
    if (store.interviewState === 'FINISHED') {
      clearInterval(checkInterval)
      isThinking.value = false
      interviewEnded.value = true
    } else if (store.interviewState === 'QUESTION' || store.interviewState === 'FOLLOW_UP' || store.interviewState === 'CORRECT') {
      clearInterval(checkInterval)
      isThinking.value = false
      scrollToBottom()
    }
  }, 300)
}

function handleExit() {
  // 复用 App.vue 中的全局 Element Plus 风格退出确认弹窗
  store.showExitConfirm()
}

function handleArchive() {
  ElMessage.success('面试结果已自动保存')
  store.resetInterview()
  interviewEnded.value = false
}

function handleRestart() {
  store.resetInterview()
  interviewEnded.value = false
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

function formatTime(time: string) {
  try {
    return new Date(time).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

function formatMessage(text: string) {
  return text.replace(/\n/g, '<br>')
}
</script>

<style scoped>
.interview-view {
  height: 100%;
  padding: 16px;
}

.interview-setup {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.setup-card {
  max-width: 500px;
  width: 100%;
}

.setup-card h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.setup-desc {
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 24px;
}

.setup-form {
  margin-top: 20px;
}

.slider-value {
  margin-left: 12px;
  font-weight: 600;
  color: var(--primary-color);
}

.form-hint {
  margin-left: 8px;
  color: var(--text-secondary);
  font-size: 13px;
}

/* 面试进行中 */
.interview-active {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.interview-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 12px;
  padding: 12px 20px;
}

.status-section {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.progress-section {
  flex: 1;
  max-width: 300px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.progress-label {
  font-size: 12px;
  color: var(--text-secondary);
  white-space: nowrap;
}

.interview-chat {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
  margin-bottom: 12px;
}

.msg-content {
  white-space: pre-wrap;
}

.msg-time {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.interview-input {
  background: var(--card-bg);
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.04);
}

/* 面试结束 */
.interview-ended {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 24px;
}

.score-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.score-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.score-number {
  font-size: 48px;
  font-weight: 700;
}

.score-unit {
  font-size: 16px;
}

.completion-rate {
  font-size: 16px;
  color: var(--primary-color);
  font-weight: 600;
}

.end-actions {
  display: flex;
  gap: 12px;
}
</style>
