/**
 * QWebChannel 桥接工具
 *
 * 封装与 Python 后端的 QWebChannel 通信。
 * 在桌面环境中通过 QWebChannel 通信；在浏览器开发环境中用模拟数据。
 */

import { useAppStore } from '@/stores'
import { ElNotification } from 'element-plus'

let backend: any = null
let initialized = false

/**
 * 初始化后端连接
 */
export function initBackend(): Promise<void> {
  return new Promise((resolve) => {
    const store = useAppStore()

    // 检查是否在 QWebEngine 环境中
    if (typeof (window as any).QWebChannel !== 'undefined' && (window as any).qt) {
      new (window as any).QWebChannel((window as any).qt.webChannelTransport, (channel: any) => {
        backend = channel.objects.backend
        ;(window as any).backendObj = backend  // 暴露给全局，供窗口控制使用
        store.setConnected(true)
        store.setBackendReady(true)
        setupListeners()
        loadInitialData()
        resolve()
      })
    } else {
      // 浏览器开发模式 - 模拟后端
      console.log('[Bridge] 开发模式 - QWebChannel 不可用，使用模拟数据')
      setTimeout(() => {
        store.setConnected(true)
        store.setBackendReady(true)
        // 模拟初始化
        store.config = {
          theme: 'light',
          knowledge_base_path: 'D:/Obsidian Vault/Knowledge Base',
          interviews_path: 'D:/Obsidian Vault/Interviews',
          rag_mode: 'tfidf',
        }
        store.version = '1.0.0'
        resolve()
      }, 500)
    }
  })
}

function setupListeners() {
  if (!backend) return

  // RAG 结果监听
  if (backend.rag_result) {
    backend.rag_result.connect((resultJson: string) => {
      const store = useAppStore()
      try {
        const data = JSON.parse(resultJson)
        store.ragResult.answer = data.answer || ''
        store.ragResult.sources = data.sources || []
        store.ragResult.cost = data.cost || {}
        store.ragLoading = false
      } catch (e) {
        console.error('Failed to parse RAG result:', e)
        store.ragLoading = false
      }
    })
  }

  // RAG 错误监听
  if (backend.rag_error) {
    backend.rag_error.connect((errorMsg: string) => {
      const store = useAppStore()
      store.ragError = errorMsg
      store.ragLoading = false
    })
  }

  // 面试进度监听
  if (backend.interview_progress) {
    backend.interview_progress.connect((eventType: string, dataJson: string) => {
      const store = useAppStore()
      try {
        const data = JSON.parse(dataJson)

        if (eventType === 'agent_state') {
          store.interviewState = data.state
          store.interviewActive = data.state !== 'FINISHED'

          // 添加 AI 消息
          store.addInterviewMessage({
            role: 'ai',
            content: data.response,
            time: new Date().toISOString(),
          })

          if (data.score) {
            store.interviewScore = data.score
          }
          if (data.completion_rate) {
            store.interviewCompletionRate = data.completion_rate
          }
        } else if (eventType === 'midway_saved') {
          store.interviewActive = false
          store.interviewState = 'FINISHED'
          if (data.score !== undefined) {
            store.interviewScore = data.score
          }
          if (data.partial_score !== undefined) {
            store.interviewScore = data.partial_score
          }
          if (data.completion_rate !== undefined) {
            store.interviewCompletionRate = data.completion_rate
          }
        } else if (eventType === 'archive_done') {
          if (data.ok && data.path) {
            store.setArchivedPath(data.path, data.interviews_path || '')
            const fn = (data.filename || '').replace(/\.md$/, '') || '面试记录'
            ElNotification({
              title: '已保存面试记录',
              message: `${fn} 已归档到：${data.path}`,
              type: 'success',
              duration: 6000,
            })
          } else {
            console.warn('[archive_done] failed:', data.error)
          }
        }
      } catch (e) {
        console.error('Failed to parse interview progress:', e)
      }
    })
  }

  // 面试错误监听
  if (backend.interview_error) {
    backend.interview_error.connect((errorMsg: string) => {
      console.error('Interview error:', errorMsg)
    })
  }

  // 检查更新结果监听
  if (backend.update_check_result) {
    backend.update_check_result.connect((resultJson: string) => {
      console.log('Update check result:', resultJson)
    })
  }
}

function loadInitialData() {
  if (!backend) return

  const store = useAppStore()

  // 获取版本号
  try {
    backend.get_version((result: string) => {
      store.version = result
    })
  } catch (e) {}

  // 获取配置
  try {
    backend.get_config((result: string) => {
      try {
        store.setConfig(JSON.parse(result))
      } catch (e) {}
    })
  } catch (e) {}

  // 获取知识库统计
  try {
    backend.get_knowledge_stats((result: string) => {
      try {
        Object.assign(store.knowledgeStats, JSON.parse(result))
      } catch (e) {}
    })
  } catch (e) {}

  // 获取成本统计
  try {
    backend.get_cost_stats((result: string) => {
      try {
        Object.assign(store.costStats, JSON.parse(result))
      } catch (e) {}
    })
  } catch (e) {}
}

/**
 * 执行 RAG 查询
 */
export function ragQuery(query: string) {
  const store = useAppStore()
  store.ragLoading = true
  store.ragError = ''

  if (backend) {
    backend.rag_query(query)
  } else {
    // 开发模式模拟
    setTimeout(() => {
      store.ragResult.answer = `这是对"${query}"的模拟回答。在桌面环境中，这里会显示基于知识库的RAG增强回答。`
      store.ragResult.sources = [
        { doc_id: 'Python/001.md', score: 0.85, preview: 'Python装饰器相关...' },
        { doc_id: 'Knowledge Base/notes.md', score: 0.72, preview: '知识笔记内容...' },
      ]
      store.ragLoading = false
    }, 1000)
  }
}

/**
 * 启动面试
 */
export function startInterview(config: object) {
  if (backend) {
    backend.start_interview(JSON.stringify(config))
  }
}

/**
 * 提交回答
 */
export function submitAnswer(answer: string) {
  const store = useAppStore()
  // 添加用户消息
  store.addInterviewMessage({
    role: 'user',
    content: answer,
    time: new Date().toISOString(),
  })

  if (backend) {
    backend.submit_answer(answer)
  }
}

/**
 * 中途保存并退出
 */
export function saveMidway() {
  if (backend) {
    backend.save_midway()
  }
}

/**
 * 放弃当前面试，直接退出（不保存）
 */
export function discardInterview() {
  const be = backend || (window as any).backendObj
  if (be && be.discard_interview) {
    be.discard_interview()
  }
}

/**
 * 归档面试结果
 */
export function archiveInterview(sessionData: any, score: number, completionRate: number, transcript: string) {
  if (backend) {
    backend.archive_interview(JSON.stringify({
      session: sessionData,
      score,
      completion_rate: completionRate,
      transcript,
    }))
  }
}

/**
 * 获取单条面试记录详情（markdown 全文）
 */
export async function getInterviewDetail(filename: string): Promise<{ ok: boolean; content?: string; filename?: string; error?: string }> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('get_interview_detail', filename)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '读取失败' }
  }
}

/**
 * 删除面试记录（同步删除 md 源文件 + 同步生成的 html/pdf/docx 导出文件）
 */
export async function deleteInterview(filename: string): Promise<{ ok: boolean; deleted?: string[]; error?: string }> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('delete_interview', filename)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '删除失败' }
  }
}

/**
 * 将面试记录导出为指定格式
 * @param fmt 'md' | 'html' | 'pdf' | 'docx'
 */
export async function exportInterview(
  filename: string,
  fmt: 'md' | 'html' | 'pdf' | 'docx'
): Promise<{ ok: boolean; path?: string; filename?: string; error?: string }> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('export_interview', filename, fmt)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '导出失败' }
  }
}

/**
 * 系统文件另存为对话框（将后台导出的临时文件复制到用户指定位置）
 */
export async function saveFileDialog(
  sourcePath: string,
  suggestedName: string
): Promise<{ ok: boolean; saved_path?: string; cancelled?: boolean; error?: string }> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('save_file_dialog', sourcePath, suggestedName)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '保存失败' }
  }
}

/**
 * 弹出系统目录选择对话框（设置页选择存档路径使用）
 */
export async function selectDirectory(currentPath: string): Promise<{
  ok: boolean
  path?: string
  cancelled?: boolean
  error?: string
}> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('select_directory', currentPath)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '选择目录失败' }
  }
}

/**
 * 用系统默认应用打开文件或目录（Windows 下目录用 explorer / 文件用 explorer /select）
 */
export async function openPath(path: string): Promise<{ ok: boolean; error?: string }> {
  if (!backend) {
    return { ok: false, error: '后端未连接' }
  }
  try {
    const result = await callSync('open_path', path)
    if (result && typeof result === 'object') return result
    return { ok: false, error: '响应格式异常' }
  } catch (e: any) {
    return { ok: false, error: e?.message || '打开失败' }
  }
}

/**
 * 更新配置
 */
export function updateConfig(updates: object) {
  if (backend) {
    backend.update_config(JSON.stringify(updates))
  }
}

/**
 * 检查更新
 */
export function checkUpdate() {
  if (backend) {
    backend.check_update()
  }
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({ has_update: false, current: '1.0.0' })
    }, 2000)
  })
}

/**
 * 在系统浏览器中打开 URL
 */
export function openUrl(url: string): void {
  const be = backend || (window as any).backendObj
  if (!be || !be.open_url) return
  try {
    be.open_url(url)
  } catch (e) {
    console.error('openUrl failed:', e)
  }
}

/**
 * 调用后端同步方法
 */
export function callSync(method: string, ...args: any[]): Promise<any> {
  return new Promise((resolve, reject) => {
    if (!backend) {
      reject(new Error('Backend not connected'))
      return
    }
    try {
      const callback = (result: string) => {
        try {
          resolve(JSON.parse(result))
        } catch {
          resolve(result)
        }
      }
      ;(backend as any)[method](...args, callback)
    } catch (e) {
      reject(e)
    }
  })
}
