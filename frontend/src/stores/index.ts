import { ref, reactive } from 'vue'
import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', () => {
  // 后端连接状态
  const connected = ref(false)
  const backendReady = ref(false)

  // 全局状态
  const config = reactive<Record<string, any>>({})
  const version = ref('')

  // RAG 查询状态
  const ragLoading = ref(false)
  const ragError = ref('')
  const ragResult = reactive({
    answer: '',
    sources: [] as any[],
    cost: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0, yuan: 0 },
  })

  // 面试状态
  const interviewActive = ref(false)
  const interviewState = ref('IDLE')
  const interviewMessages = reactive<any[]>([])
  const interviewScore = ref(0)
  const interviewCompletionRate = ref(0)
  // 最近一次归档产物的绝对路径（用于弹"已保存到..."通知）
  const lastArchivedPath = ref('')
  const lastArchivedDir = ref('')
  function setArchivedPath(path: string, dir: string) {
    lastArchivedPath.value = path
    lastArchivedDir.value = dir
  }

  // 知识库统计
  const knowledgeStats = reactive({
    total: 0,
    categories: {} as Record<string, number>,
    last_updated: '',
  })

  // 成本统计
  const costStats = reactive({
    today: {} as any,
    week: {} as any,
    all: {} as any,
    daily: [] as any[],
  })

  // 面试历史
  const interviewHistory = ref<any[]>([])

  // 全局退出确认弹窗
  const exitConfirmVisible = ref(false)

  // 方法
  function setConnected(value: boolean) {
    connected.value = value
  }

  function setBackendReady(value: boolean) {
    backendReady.value = value
  }

  function setConfig(data: any) {
    Object.assign(config, data)
  }

  function setInterviewMessages(messages: any[]) {
    interviewMessages.length = 0
    interviewMessages.push(...messages)
  }

  function addInterviewMessage(msg: any) {
    interviewMessages.push(msg)
  }

  function resetInterview() {
    interviewActive.value = false
    interviewState.value = 'IDLE'
    interviewMessages.length = 0
    interviewScore.value = 0
    interviewCompletionRate.value = 0
    // 注意：lastArchivedPath 是历史归档记录 —— 由下次 archive_done 覆盖即可，这里保留
  }

  // ── 窗口控制 ──────────────────────────────────────────────────

  function minimizeWindow() {
    const win = window as any
    if (win.qt && win.backendObj) {
      win.backendObj.window_minimize()
    }
  }

  function maximizeWindow() {
    const win = window as any
    if (win.qt && win.backendObj) {
      win.backendObj.window_maximize()
    }
  }

  function closeWindow() {
    const win = window as any
    if (win.qt && win.backendObj) {
      win.backendObj.window_close()
    }
  }

  /** 打开全局退出确认弹窗（任何页面点 X 都走这里） */
  function showExitConfirm() {
    exitConfirmVisible.value = true
  }

  /** 直接退出应用，不再弹窗（用于全局弹窗中已确认后的兜底） */
  function quitApp() {
    const win = window as any
    if (win.qt && win.backendObj) {
      win.backendObj.window_close()
    } else {
      window.close()
    }
  }

  /** 退出面试回到主页，不退出整个软件 */
  function exitInterview() {
    exitConfirmVisible.value = false
    resetInterview()
  }

  function startWindowDrag() {
    const win = window as any
    if (win.qt && win.backendObj) {
      win.backendObj.window_start_drag()
    }
  }

  return {
    connected,
    backendReady,
    config,
    version,
    ragLoading,
    ragError,
    ragResult,
    interviewActive,
    interviewState,
    interviewMessages,
    interviewScore,
    interviewCompletionRate,
    knowledgeStats,
    costStats,
    interviewHistory,
    setConnected,
    setBackendReady,
    setConfig,
    setInterviewMessages,
    addInterviewMessage,
    resetInterview,
    minimizeWindow,
    maximizeWindow,
    closeWindow,
    showExitConfirm,
    quitApp,
    exitInterview,
    exitConfirmVisible,
    startWindowDrag,
    lastArchivedPath,
    lastArchivedDir,
    setArchivedPath,
  }
})
