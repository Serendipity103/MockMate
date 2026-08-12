<template>
  <div class="app-container" :data-theme="theme">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2 class="app-title">
          <el-icon><Headset /></el-icon>
          AI 面试助手
        </h2>
      </div>

      <nav class="sidebar-nav">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="connection-status" :class="{ connected: store.connected }">
          <span class="status-dot-inline"></span>
          {{ store.connected ? '后端已连接' : '后端未连接' }}
        </div>
        <div class="version-text">v{{ store.version || '1.0.0' }}</div>
        <div class="copyright-text">&copy; 2026 AI 面试助手</div>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <TitleBar />
      <div class="content-body">
        <router-view />
      </div>
    </main>

    <!-- 全局退出确认弹窗 — 与前端 Element Plus 风格统一 -->
    <el-dialog
      v-model="store.exitConfirmVisible"
      :title="hasActiveInterview ? '退出确认' : '退出应用'"
      width="440px"
      :close-on-click-modal="false"
      :show-close="true"
      :before-close="beforeExitClose"
    >
      <div class="exit-dialog-body">
        <template v-if="hasActiveInterview">
          <p style="line-height: 1.6; margin: 0;">
            面试正在进行中，退出方式可任选其一：
          </p>
          <ul style="line-height: 1.6; margin: 8px 0 0; padding-left: 20px; color: #606266;">
            <li>
              <b>保存进度并退出</b> —— 保留已完成题目记录、完成度和部分得分，下次可继续。
            </li>
            <li>
              <b>不保存并退出</b> —— 丢弃当前面试所有进度，下次重新开始。
            </li>
          </ul>
        </template>
        <template v-else>
          <p style="line-height: 1.6; margin: 0;">
            确定要退出 AI 面试助手吗？
          </p>
        </template>
      </div>
      <template #footer>
        <el-button @click="onExitCancel">取消</el-button>
        <template v-if="hasActiveInterview">
          <el-button
            type="danger"
            plain
            :loading="exitAction === 'discard'"
            @click="onExitDiscard"
          >
            不保存并退出
          </el-button>
          <el-button
            type="primary"
            :loading="exitAction === 'save'"
            @click="onExitSave"
          >
            保存进度并退出
          </el-button>
        </template>
        <el-button
          v-else
          type="primary"
          :loading="exitAction === 'quit'"
          @click="onExitQuit"
        >
          确定退出
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Headset, ChatDotRound, VideoCamera,
  Collection, Clock, DataAnalysis, Setting, InfoFilled
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '@/stores'
import { discardInterview, saveMidway } from '@/utils/bridge'
import TitleBar from '@/components/TitleBar.vue'

const route = useRoute()
const router = useRouter()
const store = useAppStore()

const theme = computed(() => store.config.theme || 'light')

const navItems = [
  { path: '/', label: 'RAG 问答', icon: 'ChatDotRound' },
  { path: '/interview', label: '模拟面试', icon: 'VideoCamera' },
  { path: '/knowledge', label: '知识库', icon: 'Collection' },
  { path: '/history', label: '历史记录', icon: 'Clock' },
  { path: '/stats', label: '成本统计', icon: 'DataAnalysis' },
  { path: '/settings', label: '设置', icon: 'Setting' },
  { path: '/about', label: '关于', icon: 'InfoFilled' },
]

function isActive(path: string) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

// ── 全局退出确认 ──────────────────────────────────────────────
const exitAction = ref<'save' | 'discard' | 'quit' | null>(null)
const hasActiveInterview = computed(() => {
  // 只要不处于 IDLE 状态都认为是"面试进行中"
  return store.interviewActive && store.interviewState !== 'IDLE'
})

function beforeExitClose(done: () => void) {
  if (exitAction.value) {
    done()
  } else {
    // 顶部 × 等同于点"取消"
    exitAction.value = null
    done()
  }
}

function onExitCancel() {
  exitAction.value = null
  store.exitConfirmVisible = false
}

function onExitSave() {
  exitAction.value = 'save'
  const savingTip = ElMessage({
    type: 'info',
    message: '正在保存面试记录…',
    duration: 0,
  })
  saveMidway()
  // 面试中途退出: 等待后端完成保存后回到主页,不退出软件
  pollAndGoHome(() => store.interviewState === 'FINISHED' || !store.interviewActive, () => {
    savingTip.close()
    ElMessage.success('面试记录已保存，正在返回主页…')
  })
}

function onExitDiscard() {
  exitAction.value = 'discard'
  discardInterview()
  // 面试中途退出: 等待后端清空后回到主页,不退出软件
  pollAndGoHome(() => store.interviewState === 'FINISHED' || !store.interviewActive)
}

function onExitQuit() {
  // 非面试场景: 直接退出整个应用
  exitAction.value = 'quit'
  store.exitConfirmVisible = false
  store.quitApp()
}

function pollAndGoHome(predicate: () => boolean, onDone?: () => void) {
  const start = Date.now()
  const id = setInterval(() => {
    if (predicate() || Date.now() - start > 4000) {
      clearInterval(id)
      exitAction.value = null
      store.exitConfirmVisible = false
      store.resetInterview()
      router.push('/')
      onDone?.()
    }
  }, 200)
}

onMounted(() => {
  import('@/utils/bridge').then(m => m.initBackend())
})
</script>

<style scoped>
.app-container {
  display: flex;
  height: 100vh;
  background: var(--bg-color);
  border-radius: 8px;
  overflow: hidden;
}

.sidebar {
  width: var(--sidebar-width);
  min-width: var(--sidebar-width);
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  padding: 16px 0;
}

.sidebar-header {
  padding: 0 20px 20px;
  border-bottom: 1px solid var(--border-color);
}

.app-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 8px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  border-radius: 8px;
  color: var(--text-regular);
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
}

.nav-item:hover {
  background: rgba(64, 158, 255, 0.08);
  color: var(--primary-color);
}

.nav-item.active {
  background: rgba(64, 158, 255, 0.12);
  color: var(--primary-color);
  font-weight: 600;
}

.sidebar-footer {
  padding: 16px 20px 0;
  border-top: 1px solid var(--border-color);
}

.connection-status {
  font-size: 12px;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot-inline {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--danger-color);
}

.connection-status.connected .status-dot-inline {
  background: var(--success-color);
}

.main-content {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.content-body {
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.version-text {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.copyright-text {
  font-size: 10px;
  color: var(--text-secondary);
  opacity: 0.7;
  margin-top: 4px;
}
</style>
