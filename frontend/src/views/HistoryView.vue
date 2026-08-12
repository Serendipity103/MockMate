<template>
  <div class="history-view">
    <!-- ============ 头部 ============ -->
    <div class="page-header card-wrapper">
      <h2>
        <el-icon><Clock /></el-icon>
        面试历史记录
      </h2>
      <el-button :icon="Refresh" @click="loadHistory">刷新</el-button>
    </div>

    <!-- ============ 列表表格 ============ -->
    <div class="card-wrapper">
      <el-table
        :data="records"
        stripe
        empty-text="暂无面试记录"
        class="history-table"
        table-layout="fixed"
      >
        <el-table-column
          label="序号"
          width="56"
          align="center"
        >
          <template #default="{ row }">
            {{ row.seq ?? '—' }}
          </template>
        </el-table-column>
        <el-table-column
          prop="datetime"
          label="时间"
          min-width="140"
        />
        <el-table-column
          prop="direction"
          label="方向"
          min-width="100"
          align="center"
          show-overflow-tooltip
        />
        <el-table-column
          label="评分"
          width="90"
          align="center"
        >
          <template #default="{ row }">
            <span class="score-badge" :class="scoreClass(row.score)">
              {{ row.score ?? '—' }}分
            </span>
          </template>
        </el-table-column>
        <el-table-column
          label="完成率"
          width="120"
          align="center"
        >
          <template #default="{ row }">
            <el-progress
              :percentage="Math.round(row.completion_rate ?? 0)"
              :color="row.completion_rate >= 80 ? '#67c23a' : '#e6a23c'"
              :stroke-width="6"
              :show-text="true"
            />
          </template>
        </el-table-column>
        <el-table-column
          label="操作"
          width="220"
          align="center"
          fixed="right"
        >
          <template #default="{ row }">
            <div class="row-actions">
              <el-button
                size="small"
                :icon="View"
                link
                type="primary"
                @click="showDetail(row)"
              >
                查看详情
              </el-button>
              <el-dropdown
                trigger="click"
                @command="(fmt: 'md' | 'html' | 'pdf' | 'docx') => runExport(row, fmt)"
              >
                <el-button size="small" :icon="Download" link type="primary">
                  导出<el-icon class="el-icon--right"><ArrowDown /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="md">导出为 Markdown</el-dropdown-item>
                    <el-dropdown-item command="html">导出为 HTML</el-dropdown-item>
                    <el-dropdown-item command="pdf">导出为 PDF</el-dropdown-item>
                    <el-dropdown-item command="docx">导出为 Word</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
              <el-button
                size="small"
                :icon="Delete"
                link
                type="danger"
                @click.stop="confirmDelete(row)"
              >
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- ============ 统计概览 ============ -->
    <div class="history-stats card-wrapper" v-if="records.length > 0">
      <h3>面试概览</h3>
      <div class="stats-grid">
        <div class="hist-stat">
          <div class="hist-stat-num">{{ records.length }}</div>
          <div class="hist-stat-label">总面试次数</div>
        </div>
        <div class="hist-stat">
          <div class="hist-stat-num">{{ avgScore }}</div>
          <div class="hist-stat-label">平均分</div>
        </div>
        <div class="hist-stat">
          <div class="hist-stat-num">{{ avgCompletion }}%</div>
          <div class="hist-stat-label">平均完成率</div>
        </div>
        <div class="hist-stat">
          <div class="hist-stat-num">{{ maxScore }}</div>
          <div class="hist-stat-label">最高分</div>
        </div>
      </div>
    </div>

    <!-- ========================================================== -->
    <!--                    详情弹窗                                -->
    <!-- ========================================================== -->
    <el-dialog
      v-model="detailVisible"
      :title="detailTitle"
      width="760px"
      top="5vh"
      destroy-on-close
      class="detail-dialog"
      :close-on-click-modal="false"
    >
      <div v-if="detailLoading" v-loading="true" class="detail-loading"></div>

      <div v-else-if="detailError" class="detail-error">
        <el-icon class="error-icon"><CircleCloseFilled /></el-icon>
        <span>{{ detailError }}</span>
      </div>

      <div v-else class="detail-content markdown-body" v-html="renderedContent"></div>

      <!-- 详情页底部：删除 + 关闭 + 导出（多格式） -->
      <template #footer>
        <div class="dialog-footer-bar">
          <el-button
            type="danger"
            plain
            :icon="Delete"
            @click="onDetailDelete"
            :disabled="deleting"
          >
            删除记录
          </el-button>
          <div class="dialog-footer-right">
            <el-button @click="detailVisible = false">关闭</el-button>
            <el-dropdown @command="onExportCommand" trigger="click">
              <el-button type="primary" :icon="Download" :loading="exporting">
                导出记录
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="md">导出为 Markdown</el-dropdown-item>
                  <el-dropdown-item command="html">导出为 HTML</el-dropdown-item>
                  <el-dropdown-item command="pdf">导出为 PDF</el-dropdown-item>
                  <el-dropdown-item command="docx">导出为 Word</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  Clock,
  Refresh,
  View,
  CircleCloseFilled,
  CopyDocument,
  Download,
  Delete,
  ArrowDown,
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores'
import { callSync, getInterviewDetail, deleteInterview, exportInterview, saveFileDialog } from '@/utils/bridge'

const store = useAppStore()

interface InterviewRecord {
  seq: number
  score: number
  completion_rate: number
  datetime: string
  direction?: string
  path: string
  filename: string
}

const records = ref<InterviewRecord[]>([])
const currentRow = ref<InterviewRecord | null>(null)

// 详情弹窗状态
const detailVisible = ref(false)
const detailLoading = ref(false)
const detailError = ref('')
const rawContent = ref('')
const detailTitle = ref('面试详情')
const exporting = ref(false)
const deleting = ref(false)

// ============ 计算属性 ============
const avgScore = computed(() => {
  if (records.value.length === 0) return '-'
  const total = records.value.reduce((sum, r) => sum + (r.score || 0), 0)
  return Math.round(total / records.value.length)
})

const avgCompletion = computed(() => {
  if (records.value.length === 0) return '-'
  const total = records.value.reduce((sum, r) => sum + (r.completion_rate || 0), 0)
  return Math.round(total / records.value.length)
})

const maxScore = computed(() => {
  if (records.value.length === 0) return '-'
  return Math.max(...records.value.map((r) => r.score || 0))
})

const renderedContent = computed(() => (rawContent.value ? md2html(rawContent.value) : ''))

// ============ 工具 ============
function scoreClass(score: number) {
  if (score >= 80) return 'score-high'
  if (score >= 60) return 'score-mid'
  return 'score-low'
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function md2html(md: string): string {
  let html = escapeHtml(md)
  html = html.replace(/```([\s\S]*?)```/g, (_m, p1) => `<pre class="md-pre"><code>${p1.trim()}</code></pre>`)
  html = html.replace(/^######\s?(.*)$/gm, '<h6>$1</h6>')
  html = html.replace(/^#####\s?(.*)$/gm, '<h5>$1</h5>')
  html = html.replace(/^####\s?(.*)$/gm, '<h4>$1</h4>')
  html = html.replace(/^###\s?(.*)$/gm, '<h3>$1</h3>')
  html = html.replace(/^##\s?(.*)$/gm, '<h2>$1</h2>')
  html = html.replace(/^#\s?(.*)$/gm, '<h1>$1</h1>')
  html = html.replace(/^---+$/gm, '<hr/>')
  html = html.replace(/^>\s?(.*)$/gm, '<blockquote>$1</blockquote>')
  html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  html = html.replace(/__([^_]+)__/g, '<strong>$1</strong>')
  html = html.replace(/`([^`]+)`/g, '<code class="md-code">$1</code>')

  const lines = html.split(/\r?\n/)
  const out: string[] = []
  let inList = false
  for (const line of lines) {
    if (/^[-*]\s+/.test(line)) {
      if (!inList) {
        out.push('<ul>')
        inList = true
      }
      out.push('<li>' + line.replace(/^[-*]\s+/, '') + '</li>')
    } else {
      if (inList) {
        out.push('</ul>')
        inList = false
      }
      out.push(line)
    }
  }
  if (inList) out.push('</ul>')
  html = out.join('\n')

  html = html
    .split(/\n{2,}/)
    .map((block) => {
      const trimmed = block.trim()
      if (!trimmed) return ''
      if (/^<(h\d|ul|ol|pre|hr|blockquote)/.test(trimmed)) return trimmed
      return `<p>${trimmed.replace(/\n/g, '<br/>')}</p>`
    })
    .join('\n')

  return html
}

// ============ 数据加载 ============
async function loadHistory() {
  try {
    const data = await callSync('get_interview_history')
    records.value = Array.isArray(data) ? data : []
    store.interviewHistory = records.value
  } catch (e) {
    records.value = [
      { seq: 1, score: 85, completion_rate: 90, datetime: '2026-08-08 14:30', path: '', filename: '' },
      { seq: 2, score: 72, completion_rate: 80, datetime: '2026-08-08 10:00', path: '', filename: '' },
    ]
  }
}

// ============ 详情 ============
async function showDetail(row: InterviewRecord) {
  detailVisible.value = true
  detailLoading.value = true
  detailError.value = ''
  rawContent.value = ''
  detailTitle.value = `面试详情 · ${row.datetime} · #${row.seq ?? '—'}`
  currentRow.value = row

  if (!row.filename) {
    detailError.value = '该记录没有文件名（开发模式下无法读取详情）'
    detailLoading.value = false
    return
  }

  const result = await getInterviewDetail(row.filename)
  detailLoading.value = false

  if (!result.ok) {
    detailError.value = result.error || '读取失败'
    return
  }
  rawContent.value = result.content || ''
}

async function copyContent() {
  if (!rawContent.value) return
  try {
    await navigator.clipboard.writeText(rawContent.value)
    ElMessage.success('已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败，请手动选择')
  }
}

// ============ 列表内操作 ============
async function confirmDelete(row: InterviewRecord) {
  if (!row.filename) {
    ElMessage.warning('该记录没有文件名，无法删除')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要删除面试记录「#${row.seq} · ${row.datetime}」吗？\n此操作无法撤销。`,
      '删除确认',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
  } catch {
    return // 用户取消
  }

  const result = await deleteInterview(row.filename)
  if (result.ok) {
    ElMessage.success(`已删除（${(result.deleted || []).length} 个文件）`)
    // 若当前在详情页打开，先关闭
    if (detailVisible.value && currentRow.value?.filename === row.filename) {
      detailVisible.value = false
    }
    loadHistory()
  } else {
    ElMessage.error(result.error || '删除失败')
  }
}

// ============ 详情页内操作 ============
async function onDetailDelete() {
  if (!currentRow.value) return
  const row = currentRow.value
  if (!row.filename) {
    ElMessage.warning('该记录没有文件名，无法删除')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要删除面试记录「#${row.seq} · ${row.datetime}」吗？\n此操作无法撤销。`,
      '删除确认',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
  } catch {
    return
  }

  deleting.value = true
  const result = await deleteInterview(row.filename)
  deleting.value = false

  if (result.ok) {
    ElMessage.success(`已删除 ${(result.deleted || []).length} 个文件`)
    detailVisible.value = false
    loadHistory()
  } else {
    ElMessage.error(result.error || '删除失败')
  }
}

async function onExportCommand(fmt: 'md' | 'html' | 'pdf' | 'docx') {
  if (!currentRow.value || !currentRow.value.filename) {
    ElMessage.warning('当前记录无法导出')
    return
  }
  await runExport(currentRow.value, fmt)
}

async function runExport(row: InterviewRecord, fmt: 'md' | 'html' | 'pdf' | 'docx') {
  if (!row.filename) {
    ElMessage.warning('该记录没有文件名，无法导出')
    return
  }
  exporting.value = true
  const result = await exportInterview(row.filename, fmt)
  exporting.value = false

  if (!result.ok || !result.path) {
    ElMessage.error(result.error || `${fmt.toUpperCase()} 导出失败`)
    return
  }

  // 弹出系统原生另存为对话框，让用户选择保存位置
  const suggestedName = result.filename || row.filename.replace(/\.md$/, `.${fmt}`)
  const saveResult = await saveFileDialog(result.path, suggestedName)

  if (saveResult.cancelled) {
    return  // 用户取消，不报错，不提示
  }
  if (!saveResult.ok) {
    ElMessage.error(saveResult.error || '保存文件失败')
    return
  }

  const fmtLabel: Record<string, string> = {
    md: 'Markdown',
    html: 'HTML',
    pdf: 'PDF',
    docx: 'Word',
  }
  ElMessage.success(`已导出为 ${fmtLabel[fmt]}（${saveResult.saved_path}）`)
}

onMounted(loadHistory)
</script>

<style scoped>
.history-view {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-header h2 {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 表格通用样式 */
.history-table {
  width: 100%;
}

.history-table :deep(.el-table__header-wrapper th) {
  background: #fafbfc;
  color: #303133;
  font-weight: 600;
}

.history-table :deep(.cell) {
  word-break: break-word;
}

.score-badge {
  font-weight: 700;
  font-size: 15px;
}

.score-high { color: #67c23a; }
.score-mid { color: #e6a23c; }
.score-low { color: #f56c6c; }

/* ============ 统计 ============ */
.history-stats h3 {
  margin-bottom: 16px;
}

.stats-grid {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.hist-stat {
  text-align: center;
  min-width: 80px;
}

.hist-stat-num {
  font-size: 28px;
  font-weight: 700;
  color: var(--primary-color, #409eff);
}

.hist-stat-label {
  font-size: 13px;
  color: var(--text-secondary, #606266);
}

/* ============ 操作列 ============ */
.row-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  white-space: nowrap;
}

.row-actions :deep(.el-dropdown) {
  display: inline-flex;
  align-items: center;
}

.row-actions .el-button {
  padding: 2px 4px;
}

/* ============ 详情弹窗 ============ */
.detail-loading {
  min-height: 280px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.detail-error {
  min-height: 220px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
  justify-content: center;
  color: #f56c6c;
}

.detail-error .error-icon {
  font-size: 32px;
}

.detail-content {
  max-height: 60vh;
  overflow-y: auto;
  padding: 8px 4px;
  line-height: 1.7;
  font-size: 14px;
  color: #303133;
}

.detail-content :deep(h1) {
  font-size: 20px;
  margin: 12px 0 10px;
  border-bottom: 2px solid #409eff;
  padding-bottom: 6px;
}
.detail-content :deep(h2) {
  font-size: 17px;
  margin: 18px 0 8px;
  color: #409eff;
}
.detail-content :deep(h3) {
  font-size: 15px;
  margin: 14px 0 6px;
}
.detail-content :deep(blockquote) {
  border-left: 4px solid #409eff;
  background: rgba(64, 158, 255, 0.08);
  padding: 8px 12px;
  margin: 8px 0;
  color: #606266;
}
.detail-content :deep(hr) {
  border: none;
  border-top: 1px dashed #dcdfe6;
  margin: 16px 0;
}
.detail-content :deep(p) {
  margin: 6px 0;
}
.detail-content :deep(ul) {
  padding-left: 22px;
}
.detail-content :deep(li) {
  margin: 4px 0;
}
.detail-content :deep(.md-code) {
  background: rgba(27, 31, 35, 0.08);
  padding: 1px 6px;
  border-radius: 4px;
  font-family: Consolas, Monaco, monospace;
  font-size: 13px;
}
.detail-content :deep(.md-pre) {
  background: #1e1e1e;
  color: #e6e6e6;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
}
.detail-content :deep(strong) {
  color: #409eff;
}

/* ============ 详情页底部布局 ============ */
.dialog-footer-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.dialog-footer-right {
  display: flex;
  gap: 8px;
  align-items: center;
}
</style>
