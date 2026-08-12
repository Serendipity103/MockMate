<template>
  <div class="chat-view">
    <div class="chat-header card-wrapper">
      <h2>
        <el-icon><ChatDotRound /></el-icon>
        RAG 知识库问答
      </h2>
      <span class="chat-subtitle">基于题库+知识库双源检索，AI 增强回答</span>
    </div>

    <div class="chat-body">
      <!-- 对话消息 -->
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="empty-state">
          <el-icon :size="48"><ChatDotRound /></el-icon>
          <p>输入你的问题，AI 将从知识库中检索相关信息并给出增强回答</p>
          <div class="quick-questions">
            <el-tag
              v-for="q in quickQuestions"
              :key="q"
              class="quick-tag"
              @click="sendMessage(q)"
            >{{ q }}</el-tag>
          </div>
        </div>

        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          class="message-wrapper"
        >
          <div
            class="message-bubble"
            :class="msg.role === 'user' ? 'message-user' : 'message-ai'"
          >
            <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
            <div class="message-time">{{ formatTime(msg.time) }}</div>
          </div>

          <!-- 引用来源 -->
          <div v-if="msg.sources && msg.sources.length > 0" class="sources-panel">
            <div class="sources-title">📚 引用来源</div>
            <div v-for="src in msg.sources" :key="src.doc_id" class="source-item">
              <div class="source-id">{{ src.doc_id }}</div>
              <div class="source-score">相似度: {{ (src.score * 100).toFixed(0) }}%</div>
              <div class="source-preview">{{ src.preview }}</div>
            </div>
          </div>
        </div>

        <!-- 加载中 -->
        <div v-if="store.ragLoading" class="message-wrapper">
          <div class="message-bubble message-ai">
            <el-icon class="is-loading"><Loading /></el-icon>
            正在检索知识库...
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="chat-input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="3"
          placeholder="输入你的问题，如：Python中装饰器的原理是什么？"
          @keydown.enter="handleEnterKey"
          resize="none"
        />
        <div class="input-actions">
          <div class="input-hint">
            <el-icon><InfoFilled /></el-icon>
            RAG 检索模式: {{ store.config.rag_mode === 'tfidf' ? 'TF-IDF（默认）' : 'Embedding API' }}
          </div>
          <el-button
            type="primary"
            :loading="store.ragLoading"
            :disabled="!inputText.trim()"
            @click="sendMessage(inputText)"
          >
            发送 <el-icon><Promotion /></el-icon>
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { ChatDotRound, Loading, Promotion, InfoFilled } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import { ragQuery } from '@/utils/bridge'

const store = useAppStore()
const inputText = ref('')
const messagesContainer = ref<HTMLElement>()

interface Message {
  role: 'user' | 'ai'
  content: string
  time: string
  sources?: any[]
}

const messages = ref<Message[]>([])

const quickQuestions = [
  'RAG 检索增强生成的原理是什么？',
  'Python 装饰器的实现原理',
  '进程和线程的区别',
  '什么是 TF-IDF？',
]

function handleEnterKey(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage(inputText.value)
  }
  // Shift+Enter → 让默认行为（换行）通过
}

function sendMessage(text: string) {
  if (!text.trim() || store.ragLoading) return

  const query = text.trim()
  inputText.value = ''

  // 添加用户消息
  messages.value.push({
    role: 'user',
    content: query,
    time: new Date().toISOString(),
  })

  // 调用 RAG
  ragQuery(query)

  // 监听结果（简单轮询方式）
  const checkInterval = setInterval(() => {
    if (!store.ragLoading) {
      clearInterval(checkInterval)
      const sources = [...store.ragResult.sources]
      messages.value.push({
        role: 'ai',
        content: store.ragResult.answer || '抱歉，查询失败',
        time: new Date().toISOString(),
        sources,
      })
      scrollToBottom()
    }
  }, 200)

  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

function formatTime(time: string) {
  try {
    return new Date(time).toLocaleTimeString('zh-CN', {
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return ''
  }
}

function renderMarkdown(text: string) {
  // 简单的 Markdown 渲染（粗体、代码、换行）
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code style="background:#f0f0f0;padding:2px 6px;border-radius:4px;">$1</code>')
    .replace(/\n/g, '<br>')
}
</script>

<style scoped>
.chat-view {
  display: flex;
  flex-direction: column;
  height: 100%;
  align-items: center;
}

.chat-header {
  width: calc(100% - 32px);
  max-width: 720px;
  margin: 16px auto 0 auto;
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-header h2 {
  font-size: 18px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.chat-subtitle {
  font-size: 13px;
  color: var(--text-secondary);
}

.chat-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  width: calc(100% - 32px);
  max-width: 720px;
  margin: 16px auto;
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
  padding-bottom: 16px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-secondary);
  gap: 16px;
}

.empty-state p {
  font-size: 14px;
  max-width: 400px;
  text-align: center;
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.quick-tag {
  cursor: pointer;
  transition: all 0.2s;
}

.quick-tag:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
}

.message-wrapper {
  margin-bottom: 16px;
}

.message-time {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 4px;
  text-align: right;
}

.message-content {
  white-space: pre-wrap;
}

.sources-panel {
  margin-top: 8px;
  padding: 12px;
  background: var(--card-bg);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
}

.sources-title {
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--text-primary);
}

.source-item {
  padding: 6px 0;
  border-bottom: 1px solid var(--border-color);
}

.source-item:last-child {
  border-bottom: none;
}

.source-id {
  color: var(--primary-color);
  font-size: 12px;
}

.source-score {
  color: var(--text-secondary);
  font-size: 11px;
}

.source-preview {
  color: var(--text-regular);
  font-size: 12px;
  margin-top: 2px;
}

.chat-input-area {
  background: var(--card-bg);
  border-radius: 12px;
  padding: 12px;
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.04);
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.input-hint {
  font-size: 12px;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
